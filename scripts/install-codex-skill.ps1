param(
    [string]$Dest = "$env:USERPROFILE\.codex\skills\test-gap",
    [switch]$Overwrite
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $repoRoot "skill\test-gap"

if (-not (Test-Path -LiteralPath (Join-Path $source "SKILL.md"))) {
    throw "Skill source not found: $source"
}

$resolvedRepo = (Resolve-Path -LiteralPath $repoRoot).Path
$resolvedSource = (Resolve-Path -LiteralPath $source).Path
if (-not $resolvedSource.StartsWith($resolvedRepo)) {
    throw "Refusing to install from outside repo: $resolvedSource"
}

if (Test-Path -LiteralPath $Dest) {
    if (-not $Overwrite) {
        throw "Destination already exists: $Dest. Re-run with -Overwrite to replace it."
    }
    Remove-Item -LiteralPath $Dest -Recurse -Force
}

$parent = Split-Path -Parent $Dest
New-Item -ItemType Directory -Force -Path $parent | Out-Null
Copy-Item -LiteralPath $source -Destination $Dest -Recurse

Write-Output "Installed test-gap skill to $Dest"
Write-Output "Restart Codex to pick up new skills."

