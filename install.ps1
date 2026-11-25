[CmdletBinding()]
param(
    [ValidateSet("copy", "link")]
    [string]$Mode = "copy",
    [switch]$Force
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceSkillsDir = Join-Path $RepoRoot "skills"
$TargetSkillsDir = Join-Path $HOME ".agents\skills"
$GeminiConfigDir = Join-Path $HOME ".gemini\config"
$GeminiSkillsJson = Join-Path $GeminiConfigDir "skills.json"
$SkillNames = @("project-memory", "handoff")

if (-not (Test-Path $SourceSkillsDir)) {
    throw "Skills directory not found: $SourceSkillsDir"
}

New-Item -ItemType Directory -Path $TargetSkillsDir -Force | Out-Null

foreach ($name in $SkillNames) {
    $src = Join-Path $SourceSkillsDir $name
    $dst = Join-Path $TargetSkillsDir $name

    if (-not (Test-Path (Join-Path $src "SKILL.md"))) {
        throw "Invalid skill source (missing SKILL.md): $src"
    }

    if (Test-Path $dst) {
        $item = Get-Item $dst -Force
        if ($Mode -eq "link" -and $item.LinkType -eq "Junction" -and ($item.Target -contains $src)) {
            Write-Host "[SKIP] $name already linked -> $src"
            continue
        }
        if (-not $Force) {
            throw "Target already exists: $dst (re-run with -Force to replace)"
        }
        if ($item.LinkType) {
            # Remove junction/symlink safely without deleting target contents
            [System.IO.Directory]::Delete($dst)
        } else {
            Remove-Item -LiteralPath $dst -Recurse -Force
        }
    }

    if ($Mode -eq "link") {
        New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
        Write-Host "[LINK] $dst -> $src"
    } else {
        Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force
        Write-Host "[COPY] $src -> $dst"
    }
}

# Safely create or merge ~/.gemini/config/skills.json for Antigravity
New-Item -ItemType Directory -Path $GeminiConfigDir -Force | Out-Null
$entryPath = "~/.agents/skills"

if (Test-Path $GeminiSkillsJson) {
    $raw = Get-Content -LiteralPath $GeminiSkillsJson -Raw -Encoding UTF8
    $cfg = if ([string]::IsNullOrWhiteSpace($raw)) { [PSCustomObject]@{} } else { $raw | ConvertFrom-Json }
} else {
    $cfg = [PSCustomObject]@{}
}

if (-not ($cfg.PSObject.Properties.Name -contains "entries") -or $null -eq $cfg.entries) {
    $cfg | Add-Member -NotePropertyName "entries" -NotePropertyValue @() -Force
}

$entriesList = @($cfg.entries)
$alreadyRegistered = $false
foreach ($e in $entriesList) {
    if ($e.path -eq $entryPath) {
        $alreadyRegistered = $true
        break
    }
}

if (-not $alreadyRegistered) {
    $entriesList += [PSCustomObject]@{ path = $entryPath }
    $cfg.entries = $entriesList
    $jsonOut = ($cfg | ConvertTo-Json -Depth 10) + "`n"
    [System.IO.File]::WriteAllText($GeminiSkillsJson, $jsonOut, [System.Text.UTF8Encoding]::new($false))
    Write-Host "[CONF] Registered $entryPath in $GeminiSkillsJson"
} else {
    Write-Host "[SKIP] $entryPath already registered in $GeminiSkillsJson"
}

Write-Host ""
Write-Host "Done! Open a new session in Codex or Antigravity to use 'project-memory' and 'handoff'."
