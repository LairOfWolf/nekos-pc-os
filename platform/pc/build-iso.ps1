<#
.SYNOPSIS
    Builds the Nekos OS PC installer image (a bootable USB / DVD .iso) on Windows.

.DESCRIPTION
    The image is built inside a small Debian 13 VM in VirtualBox, because the
    build tools are Linux ones. Stages, in order:

      create   Create the builder VM and its dynamic disk.
      install  Unattended Debian base install from the pinned netinst ISO.
      build    Copy this project into the builder VM, run
               platform/pc/build-iso.sh there and copy the finished .iso and
               its SHA-256 back to dist\.

    The builder VM is kept, so after a change only "build" is needed.

    To save disk space, each build clears its working files inside the
    builder VM afterwards and keeps only the two newest images in the dist
    folder (tools\prune-dist.ps1; -KeepImages changes the number).

    Nothing here touches Windows partitions or any real drive. All VM files
    live under build\ and the deliverable under dist\. Writing the .iso to a
    USB stick is done by the person installing, with a tool of their choice.

.EXAMPLE
    .\platform\pc\build-iso.ps1 -Stage all
.EXAMPLE
    .\platform\pc\build-iso.ps1 -Stage build
.EXAMPLE
    .\platform\pc\build-iso.ps1 -Stage build -Fast
    Quicker, larger image (lighter compression) for trying a change.
#>
[CmdletBinding()]
param(
    [ValidateSet('all', 'create', 'install', 'build')]
    [string[]]$Stage = @('build'),
    [string]$VmName = 'nekos-pc-builder',
    [int]$SshPort = 2224,
    [int]$HttpPort = 8099,
    [switch]$Fast,
    [switch]$KeepRunning,
    # How many images to keep in dist\ after a build; older ones are deleted.
    [int]$KeepImages = 2
)

$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Build = Join-Path $Root 'build'
$Dist = Join-Path $Root 'dist'
$Cache = Join-Path $Build 'cache'
$Http = Join-Path $Build 'http'
$Keys = Join-Path $Build 'keys'
$VmDir = Join-Path $Build 'vm'
$Key = Join-Path $Keys 'build_ed25519'
$Version = (Get-Content (Join-Path $Root 'VERSION') -Raw).Trim()
$Revision = (Get-Content (Join-Path $Root 'REVISION') -Raw).Trim()

$VBox = Join-Path $env:ProgramFiles 'Oracle\VirtualBox\VBoxManage.exe'
if (-not (Test-Path $VBox)) { throw "VirtualBox not found at $VBox" }

$Conf = @{}
Get-Content (Join-Path $PSScriptRoot 'base.conf') | Where-Object { $_ -match '^\s*[A-Z0-9_]+=' } | ForEach-Object {
    $k, $v = $_ -split '=', 2
    $Conf[$k.Trim()] = $v.Trim()
}

# VBoxManage prints progress on stderr. Windows PowerShell 5.1 turns native
# stderr into errors when it is redirected and $ErrorActionPreference is
# 'Stop', so success is judged by the exit code alone.
function Invoke-VBox {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { & $VBox @args }
    finally { $ErrorActionPreference = $previous }
    if ($LASTEXITCODE -ne 0) { throw "VBoxManage $($args -join ' ') failed with exit code $LASTEXITCODE" }
}

function Get-VmState {
    $line = & $VBox showvminfo $VmName --machinereadable | Where-Object { $_ -like 'VMState=*' }
    return ($line -split '=')[1].Trim('"')
}

function Wait-VmPoweredOff([int]$TimeoutMinutes) {
    $deadline = (Get-Date).AddMinutes($TimeoutMinutes)
    while ((Get-VmState) -ne 'poweroff') {
        if ((Get-Date) -gt $deadline) { throw "VM $VmName did not power off within $TimeoutMinutes minutes" }
        Start-Sleep -Seconds 5
    }
    Start-Sleep -Seconds 3
}

$SshOpts = @('-i', $Key, '-p', "$SshPort", '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=NUL',
    '-o', 'LogLevel=ERROR', '-o', 'ConnectTimeout=5', '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=30')
$ScpOpts = $SshOpts | ForEach-Object { if ($_ -eq '-p') { '-P' } else { $_ } }

function Invoke-Guest([string]$Command) {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { & ssh @SshOpts root@127.0.0.1 $Command }
    finally { $ErrorActionPreference = $previous }
    if ($LASTEXITCODE -ne 0) { throw "Builder command failed ($LASTEXITCODE): $Command" }
}

function Invoke-GuestQuiet([string]$Command) {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { & ssh @SshOpts root@127.0.0.1 $Command 2>&1 | Out-Null }
    finally { $ErrorActionPreference = $previous }
    return ($LASTEXITCODE -eq 0)
}

function Wait-Ssh([int]$TimeoutMinutes = 5) {
    $deadline = (Get-Date).AddMinutes($TimeoutMinutes)
    while ($true) {
        if (Invoke-GuestQuiet 'true') { return }
        if ((Get-Date) -gt $deadline) { throw 'Timed out waiting for SSH in the builder VM' }
        Start-Sleep -Seconds 5
    }
}

function Start-BuildVm {
    if ((Get-VmState) -ne 'running') { Invoke-VBox startvm $VmName --type headless }
    Wait-Ssh
}

function Stop-BuildVm {
    if ((Get-VmState) -eq 'running') {
        Invoke-GuestQuiet 'systemctl poweroff' | Out-Null
        Wait-VmPoweredOff -TimeoutMinutes 5
    }
}

function Get-Iso {
    New-Item -ItemType Directory -Force $Cache | Out-Null
    $iso = Join-Path $Cache $Conf.ISO_NAME
    if (-not (Test-Path $iso)) {
        Write-Host "Downloading $($Conf.ISO_NAME) ..."
        & curl.exe -L --fail --retry 5 -o $iso $Conf.ISO_URL_CURRENT
        if ($LASTEXITCODE -ne 0) { & curl.exe -L --fail --retry 5 -o $iso $Conf.ISO_URL }
        if ($LASTEXITCODE -ne 0) { throw 'ISO download failed' }
    }
    $hash = (Get-FileHash $iso -Algorithm SHA256).Hash.ToLower()
    if ($hash -ne $Conf.ISO_SHA256) { throw "ISO checksum mismatch: $hash" }
    return $iso
}

function New-BuildKey {
    New-Item -ItemType Directory -Force $Keys | Out-Null
    if (-not (Test-Path $Key)) {
        & ssh-keygen -q -t ed25519 -N '""' -C 'nekos-build' -f $Key
        if ($LASTEXITCODE -ne 0) { throw 'ssh-keygen failed' }
    }
    # Windows OpenSSH refuses private keys that other accounts can read.
    & icacls $Key /inheritance:r /grant:r "${env:USERNAME}:F" | Out-Null
}

function Invoke-Create {
    New-Item -ItemType Directory -Force $VmDir | Out-Null
    $disk = Join-Path $VmDir "$VmName\$VmName.vdi"
    Invoke-VBox createvm --name $VmName --ostype Debian_64 --register --basefolder $VmDir
    Invoke-VBox modifyvm $VmName `
        --memory $Conf.VM_MEMORY_MB --cpus $Conf.VM_CPUS --ioapic on --rtcuseutc on `
        --graphicscontroller vmsvga --vram $Conf.VM_VRAM_MB --accelerate3d off `
        --audio-enabled off `
        --nic1 nat --nictype1 82540EM --cableconnected1 on `
        --boot1 disk --boot2 dvd --boot3 none --boot4 none `
        --firmware bios
    Invoke-VBox modifyvm $VmName --natpf1 "ssh,tcp,127.0.0.1,$SshPort,,22"
    # The unattended install fetches its answers from a web server that only
    # listens on this PC. VirtualBox 7 blocks that route unless it is allowed.
    Invoke-VBox modifyvm $VmName --nat-localhostreachable1 on
    Invoke-VBox createmedium disk --filename $disk --size $Conf.VM_DISK_MB --format VDI --variant Standard
    Invoke-VBox storagectl $VmName --name SATA --add sata --controller IntelAhci --portcount 2 --bootable on --hostiocache on
    Invoke-VBox storageattach $VmName --storagectl SATA --port 0 --device 0 --type hdd --medium $disk --nonrotational on --discard on
    Invoke-VBox storageattach $VmName --storagectl SATA --port 1 --device 0 --type dvddrive --medium emptydrive
}

function Invoke-Install {
    $iso = Get-Iso
    New-BuildKey
    New-Item -ItemType Directory -Force $Http | Out-Null

    $rootPw = -join ((48..57) + (97..122) | Get-Random -Count 20 | ForEach-Object { [char]$_ })
    Set-Content -Path (Join-Path $Keys 'build-root-password.txt') -Value $rootPw -Encoding ascii
    $pub = (Get-Content "$Key.pub" -Raw).Trim()
    $preseed = (Get-Content (Join-Path $PSScriptRoot 'preseed.cfg.in') -Raw)
    $preseed = $preseed.Replace('@HOSTNAME@', $Conf.VM_HOSTNAME).Replace('@ROOT_PW@', $rootPw).Replace('@SSH_PUBKEY@', $pub)
    [IO.File]::WriteAllText((Join-Path $Http 'preseed.cfg'), $preseed.Replace("`r`n", "`n"))

    Invoke-VBox storageattach $VmName --storagectl SATA --port 1 --device 0 --type dvddrive --medium $iso
    # On hosts where Windows' own hypervisor is active (VBS / Memory Integrity),
    # VirtualBox runs on the slower Hyper-V backend and the Debian installer can
    # stall with several virtual CPUs. Install with one; restore the count after.
    Invoke-VBox modifyvm $VmName --cpus 1
    $server = Start-Process -FilePath python -ArgumentList @('-m', 'http.server', "$HttpPort", '--bind', '127.0.0.1', '--directory', $Http) `
        -PassThru -WindowStyle Hidden
    try {
        Invoke-VBox startvm $VmName --type headless
        Start-Sleep -Seconds 20                                   # isolinux menu is up
        Invoke-VBox controlvm $VmName keyboardputscancode 01 81   # Esc -> "boot:" prompt
        Start-Sleep -Seconds 2
        Invoke-VBox controlvm $VmName keyboardputstring "auto url=http://10.0.2.2:$HttpPort/preseed.cfg hostname=$($Conf.VM_HOSTNAME) domain=localdomain"
        Start-Sleep -Seconds 1
        Invoke-VBox controlvm $VmName keyboardputscancode 1c 9c   # Enter
        Write-Host 'Debian installer running unattended; waiting for power-off ...'
        Wait-VmPoweredOff -TimeoutMinutes 90
    }
    finally {
        if ($server -and -not $server.HasExited) { Stop-Process -Id $server.Id -Force }
    }
    Invoke-VBox storageattach $VmName --storagectl SATA --port 1 --device 0 --type dvddrive --medium emptydrive
    Invoke-VBox modifyvm $VmName --cpus $Conf.VM_CPUS
    Remove-Item (Join-Path $Http 'preseed.cfg') -Force
}

function Send-Project {
    New-Item -ItemType Directory -Force $Http | Out-Null
    $bundle = Join-Path $Http 'nekos-src.tar.gz'
    # Windows' own tar, by full path: another tar earlier on PATH (Git's, for
    # example) reads "D:\..." as a remote host and fails.
    $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
    & $tar -czf $bundle -C $Root VERSION REVISION CHANGELOG.md shared platform
    if ($LASTEXITCODE -ne 0) { throw 'tar failed' }
    & scp @ScpOpts $bundle root@127.0.0.1:/root/nekos-src.tar.gz
    if ($LASTEXITCODE -ne 0) { throw 'scp failed' }
    Invoke-Guest 'rm -rf /opt/nekos-src && mkdir -p /opt/nekos-src && tar -xzf /root/nekos-src.tar.gz -C /opt/nekos-src && rm /root/nekos-src.tar.gz'
}

function Invoke-Build {
    Start-BuildVm
    Send-Project
    $options = ''
    if ($Fast) { $options = ' --fast' }
    Invoke-Guest "bash /opt/nekos-src/platform/pc/build-iso.sh$options 2>&1 | tee /var/log/nekos-build-iso.log; exit `${PIPESTATUS[0]}"

    New-Item -ItemType Directory -Force $Dist | Out-Null
    $name = "NekosOS-$Version-$Revision-pc-amd64"
    foreach ($ext in 'iso', 'iso.sha256', 'packages') {
        & scp @ScpOpts "root@127.0.0.1:/work/out/$name.$ext" (Join-Path $Dist "$name.$ext")
        if ($LASTEXITCODE -ne 0) { throw "Could not copy $name.$ext from the builder VM" }
    }
    $iso = Join-Path $Dist "$name.iso"
    $hash = (Get-FileHash $iso -Algorithm SHA256).Hash.ToLower()
    $expected = ((Get-Content "$iso.sha256" -Raw) -split '\s+')[0]
    if ($hash -ne $expected) { throw "The copied image does not match its SHA-256 ($hash, expected $expected)" }
    # Give the space the build used back to Windows: the builder's virtual
    # disk shrinks when the guest reports its free space (the disk is
    # attached with discard on).
    Invoke-GuestQuiet 'fstrim -av' | Out-Null
    if (-not $KeepRunning) { Stop-BuildVm }
    # Keep the two newest images in dist\ and delete older ones.
    & (Join-Path $Root 'tools\prune-dist.ps1') -Keep $KeepImages
    Write-Host ''
    Write-Host "Installer image: $iso"
    Write-Host ("Size           : {0:N0} MB" -f ((Get-Item $iso).Length / 1MB))
    Write-Host "SHA-256        : $hash"
}

if ($Stage -contains 'all') { $Stage = @('create', 'install', 'build') }
foreach ($s in @('create', 'install', 'build')) {
    if ($Stage -contains $s) {
        Write-Host "=== $s ===" -ForegroundColor Cyan
        & "Invoke-$s"
    }
}
