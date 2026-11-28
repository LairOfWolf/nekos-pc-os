<#
.SYNOPSIS
    Keeps only the newest system images in dist\ and deletes the older ones.

.DESCRIPTION
    Each image is 1 to 1.5 GB, so old ones add up quickly. This keeps the
    newest -Keep images (2 by default: the current one and the one before it,
    to fall back on) and deletes every older image together with the small
    files that belong to it (.sha256, .packages, .info).

    An "image" is a file in dist\ ending in .iso, .img.xz, .img or .ova.
    Newest means last written. Nothing outside dist\ is touched, and nothing
    is deleted from GitHub: published releases stay where they are.

    platform\pc\build-iso.ps1 runs this after every successful build.

.EXAMPLE
    .\tools\prune-dist.ps1            # keep the 2 newest images
.EXAMPLE
    .\tools\prune-dist.ps1 -WhatIf    # only show what would be deleted
.EXAMPLE
    .\tools\prune-dist.ps1 -Keep 3
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateRange(1, 50)]
    [int]$Keep = 2,
    [string]$Dist = ''
)

$ErrorActionPreference = 'Stop'
if (-not $Dist) { $Dist = Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')).Path 'dist' }
if (-not (Test-Path $Dist)) { Write-Host "No dist folder at $Dist; nothing to do."; return }

$images = Get-ChildItem -Path $Dist -File |
    Where-Object { $_.Name -match '\.(iso|img\.xz|img|ova)$' } |
    Sort-Object LastWriteTime -Descending

$kept = $images | Select-Object -First $Keep
$old = $images | Select-Object -Skip $Keep
foreach ($image in $kept) { Write-Host ("Keeping  {0}  ({1:N0} MB)" -f $image.Name, ($image.Length / 1MB)) }
if (-not $old) { Write-Host 'Nothing older to delete.'; return }

# The files that go with an image: same name with an extra ending, or the
# same name with the image ending swapped (name.iso -> name.packages).
function Get-ImageGroup($image) {
    $stem = $image.Name -replace '\.(iso|img\.xz|img|ova)$', ''
    Get-ChildItem -Path $Dist -File | Where-Object {
        $_.Name -eq $image.Name -or $_.Name -like "$($image.Name).*" -or
        ($_.Name -like "$stem.*" -and $_.Name -notmatch '\.(iso|img\.xz|img|ova)$')
    }
}

# Whatever belongs to a kept image is never deleted, even if an old image's
# name happens to be the start of it.
$protected = @{}
foreach ($image in $kept) { foreach ($file in (Get-ImageGroup $image)) { $protected[$file.Name] = $true } }

$freed = 0
foreach ($image in $old) {
    $group = Get-ImageGroup $image | Where-Object { -not $protected.ContainsKey($_.Name) }
    foreach ($file in $group) {
        if ($PSCmdlet.ShouldProcess($file.FullName, 'Delete')) {
            $freed += $file.Length
            Remove-Item -LiteralPath $file.FullName -Force
            Write-Host ("Deleted  {0}" -f $file.Name)
        }
    }
}
Write-Host ("Freed {0:N0} MB." -f ($freed / 1MB))
