[CmdletBinding()]
param(
    [ValidateSet('copy', 'link')]
    [string]$Mode = 'copy',
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$arguments = @('-B', (Join-Path $PSScriptRoot 'install.py'), '--mode', $Mode.ToLowerInvariant())
if ($Force) { $arguments += '--force' }
if ($DryRun) { $arguments += '--dry-run' }

if (Get-Command py.exe -ErrorAction SilentlyContinue) {
    & py.exe -3 @arguments
} elseif (Get-Command python.exe -ErrorAction SilentlyContinue) {
    & python.exe @arguments
} else {
    throw 'Python 3.10+ is required.'
}
if ($LASTEXITCODE -ne 0) { throw "Installation failed (exit code $LASTEXITCODE)." }
