param(
    [switch]$Apply,
    [switch]$ConfirmGlobalWrite,
    [switch]$AllowDirty,
    [switch]$SkipDependencyAudit,
    [switch]$Verbose
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Missing repo-local interpreter: $Python"
}

$ArgsList = @("scripts\pipeline\run_optimized_cutover.py")
if ($Apply) { $ArgsList += "--apply" }
if ($ConfirmGlobalWrite) { $ArgsList += "--confirm-global-write" }
if ($AllowDirty) { $ArgsList += "--allow-dirty" }
if ($SkipDependencyAudit) { $ArgsList += "--skip-dependency-audit" }
if ($Verbose) { $ArgsList += "--verbose" }

Push-Location $Root
try {
    & $Python @ArgsList
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
