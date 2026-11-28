<#
.SYNOPSIS
    Tries the Nekos Pi OS PC installer image in a throw-away VirtualBox VM.

.DESCRIPTION
    Creates a VM with an empty 32 GB virtual disk and the installer image in
    its DVD drive, and starts it. The VM first starts from the image (the
    disk is empty); after installing, it starts from the disk.

    Only the VM's own virtual disk under build\vm is ever written. Nothing
    here touches Windows partitions or a real drive.

.EXAMPLE
    .\platform\pc\test-vm.ps1                      # UEFI, window shown
.EXAMPLE
    .\platform\pc\test-vm.ps1 -Firmware bios       # older BIOS PC
.EXAMPLE
    .\platform\pc\test-vm.ps1 -SecureBoot          # UEFI with Secure Boot on
.EXAMPLE
    .\platform\pc\test-vm.ps1 -Remove              # delete the test VM and its disk
#>
[CmdletBinding()]
param(
    [ValidateSet('efi', 'bios')]
    [string]$Firmware = 'efi',
    [switch]$SecureBoot,
    [string]$VmName = '',
    [string]$Iso = '',
    [int]$MemoryMB = 4096,
    # One CPU by default: where Windows' own hypervisor is active (VBS /
    # Memory Integrity), VirtualBox VMs with several CPUs can freeze at start.
    [int]$Cpus = 1,
    [int]$SshPort = 2225,
    [switch]$Headless,
    [switch]$NoStart,
    [switch]$Remove
)

$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$VmDir = Join-Path $Root 'build\vm'
if (-not $VmName) { $VmName = "nekos-pc-test-$Firmware" }

$VBox = Join-Path $env:ProgramFiles 'Oracle\VirtualBox\VBoxManage.exe'
if (-not (Test-Path $VBox)) { throw "VirtualBox not found at $VBox" }

function Invoke-VBox {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { & $VBox @args }
    finally { $ErrorActionPreference = $previous }
    if ($LASTEXITCODE -ne 0) { throw "VBoxManage $($args -join ' ') failed with exit code $LASTEXITCODE" }
}

$exists = [bool](& $VBox list vms | Where-Object { $_ -like "`"$VmName`" *" })
if ($Remove) {
    if ($exists) {
        if ((& $VBox list runningvms) -match "`"$VmName`"") {
            Invoke-VBox controlvm $VmName poweroff
            Start-Sleep -Seconds 3
        }
        Invoke-VBox unregistervm $VmName --delete
        Write-Host "Removed $VmName"
    }
    else { Write-Host "$VmName does not exist" }
    return
}
if ($exists) { throw "$VmName already exists. Remove it first:  .\platform\pc\test-vm.ps1 -Firmware $Firmware -Remove" }

if (-not $Iso) {
    $found = Get-ChildItem (Join-Path $Root 'dist') -Filter 'NekosPiOS-*-pc-amd64.iso' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime | Select-Object -Last 1
    if (-not $found) { throw 'No installer image in dist\. Build one first:  .\platform\pc\build-iso.ps1' }
    $Iso = $found.FullName
}
if (-not (Test-Path $Iso)) { throw "Installer image not found: $Iso" }

New-Item -ItemType Directory -Force $VmDir | Out-Null
$disk = Join-Path $VmDir "$VmName\$VmName.vdi"
Invoke-VBox createvm --name $VmName --ostype Debian_64 --register --basefolder $VmDir
Invoke-VBox modifyvm $VmName `
    --memory $MemoryMB --cpus $Cpus --ioapic on --rtcuseutc on `
    --graphicscontroller vmsvga --vram 128 --accelerate3d off `
    --audio-driver default --audio-controller hda --audio-out on --audio-in off --audio-enabled on `
    --nic1 nat --nictype1 82540EM --cableconnected1 on `
    --mouse usbtablet --usb-ohci on --usb-ehci on --usb-xhci on `
    --boot1 disk --boot2 dvd --boot3 none --boot4 none `
    --firmware $Firmware
Invoke-VBox modifyvm $VmName --natpf1 "ssh,tcp,127.0.0.1,$SshPort,,22"
Invoke-VBox createmedium disk --filename $disk --size 32768 --format VDI --variant Standard
Invoke-VBox storagectl $VmName --name SATA --add sata --controller IntelAhci --portcount 2 --bootable on --hostiocache on
Invoke-VBox storageattach $VmName --storagectl SATA --port 0 --device 0 --type hdd --medium $disk --nonrotational on --discard on
Invoke-VBox storageattach $VmName --storagectl SATA --port 1 --device 0 --type dvddrive --medium $Iso

if ($SecureBoot) {
    if ($Firmware -ne 'efi') { throw 'Secure Boot needs -Firmware efi' }
    # Microsoft's keys, as on a shop-bought PC: Debian's boot loader is signed by them.
    Invoke-VBox modifynvram $VmName inituefivarstore
    Invoke-VBox modifynvram $VmName enrollmssignatures
    Invoke-VBox modifynvram $VmName enrollorclpk
    Invoke-VBox modifynvram $VmName secureboot --enable
}

Write-Host "Created $VmName ($Firmware$(if ($SecureBoot) { ', Secure Boot on' })) with $(Split-Path $Iso -Leaf)"
if (-not $NoStart) {
    $type = 'gui'
    if ($Headless) { $type = 'headless' }
    Invoke-VBox startvm $VmName --type $type
}
