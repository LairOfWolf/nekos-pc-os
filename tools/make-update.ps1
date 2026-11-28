<#
.SYNOPSIS
    Packs the current project files into a test update bundle for an existing
    test VM and optionally serves it to that VM.

.DESCRIPTION
    This is for trying a change BEFORE it is approved. Approved changes are
    pushed to GitHub, where plain "sudo nekos-update" picks them up.

    Creates dist\update\nekos-update.tar.gz from the working folder and prints
    its SHA-256. With -Serve it also starts a small web server that only
    listens on this PC (127.0.0.1). A VirtualBox VM using the default NAT
    network reaches it as http://10.0.2.2:8765/, which is where
    "sudo nekos-update --local" looks.

.EXAMPLE
    .\tools\make-update.ps1 -Serve
    Then, in the VM's terminal:  sudo nekos-update --local
#>
[CmdletBinding()]
param(
    [string]$Revision = '',
    [switch]$Serve,
    [int]$Port = 8765
)

$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Out = Join-Path $Root 'dist\update'
$Version = (Get-Content (Join-Path $Root 'VERSION') -Raw).Trim()

# The committed REVISION file names the revision. -Revision overrides it for a
# one-off test bundle without changing the file in the repository.
$revFile = Join-Path $Root 'REVISION'
$committed = (Get-Content $revFile -Raw).Trim()
if (-not $Revision) { $Revision = $committed }

New-Item -ItemType Directory -Force $Out | Out-Null
$bundle = Join-Path $Out 'nekos-update.tar.gz'
try {
    if ($Revision -ne $committed) { [IO.File]::WriteAllText($revFile, "$Revision`n") }
    # Windows' own tar, by full path: another tar earlier on PATH (Git's, for
    # example) reads "D:\..." as a remote host and fails.
    $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
    & $tar -czf $bundle -C $Root VERSION REVISION CHANGELOG.md shared platform
    if ($LASTEXITCODE -ne 0) { throw 'tar failed' }
}
finally {
    if ($Revision -ne $committed) { [IO.File]::WriteAllText($revFile, "$committed`n") }
}

$hash = (Get-FileHash $bundle -Algorithm SHA256).Hash.ToLower()
[IO.File]::WriteAllText("$bundle.sha256", "$hash  nekos-update.tar.gz`n")

Write-Host ''
Write-Host "Nekos Pi OS $Version test bundle ($Revision)"
Write-Host "  File    : $bundle"
Write-Host "  SHA-256 : $hash" -ForegroundColor Yellow
Write-Host ''

if ($Serve) {
    Write-Host "Serving on http://127.0.0.1:$Port/ (the VM sees it as http://10.0.2.2:$Port/)."
    Write-Host 'In the VM, open the terminal and run:  sudo nekos-update --local'
    Write-Host 'Compare the SHA-256 it shows with the one above. Press Ctrl+C here when done.'
    & python -m http.server $Port --bind 127.0.0.1 --directory $Out
}
else {
    Write-Host 'Run again with -Serve to offer it to a running test VM,'
    Write-Host 'or copy the file to a USB drive and run:  sudo nekos-update /path/to/nekos-update.tar.gz'
}
