# Install Codex pets from dncore/retro-codex-pets into $CODEX_HOME\pets.
#
#   irm https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.ps1 | iex
#   .\install.ps1 nw-ninja x4-fourth-armor     # only these
#   .\install.ps1 -List
#   .\install.ps1 -V1                          # standalone V1 fallback builds
#
# Run it from a checkout and it copies from that checkout; run it from the web
# (or with -Ref) and it downloads from GitHub. CODEX_HOME picks the Codex data
# directory (default $HOME\.codex). PET_REF picks the branch or tag.
#
# -V1 installs the standalone V1 fallback packages from pets-v1\ as <id>-v1
# (1536x1872, nine standard animations, no look directions). Use it when a
# Windows desktop build silently ignores the V2 packages (openai/codex#33220).

[CmdletBinding()]
param(
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$Pets,

    [switch]$List,
    [switch]$Help,
    [switch]$V1,
    [string]$Ref = $(if ($env:PET_REF) { $env:PET_REF } else { 'main' })
)

$ErrorActionPreference = 'Stop'
$Repo = 'dncore/retro-codex-pets'
$Raw = "https://raw.githubusercontent.com/$Repo/$Ref"
$CodexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$PetsDir = Join-Path $CodexDir 'pets'
$Known = @('nw-kunoichi', 'nw-ninja', 'x4-fourth-armor', 'x4-ultimate-armor', 'mega-man-x')
$SourceDirName = if ($V1) { 'pets-v1' } else { 'pets' }
$RemoteBase = if ($V1) { "$Raw/pets-v1" } else { "$Raw/pets" }

function Show-Usage {
    @"
Install Codex pets into $PetsDir

Usage: .\install.ps1 [pet ...]     install every pet, or only the ones named
       .\install.ps1 -List         print the available pet ids
       .\install.ps1 -V1           install the standalone V1 fallback builds (<id>-v1)
       .\install.ps1 -Help         print this message

Available pets: $($Known -join ' ')
"@ | Write-Host
}

if ($Help) { Show-Usage; return }
if ($List) { $Known | Write-Host; return }
if (-not $Pets -or $Pets.Count -eq 0) { $Pets = $Known }

foreach ($id in $Pets) {
    if ($Known -notcontains $id) {
        Write-Host "install.ps1: unknown pet '$id'. Run .\install.ps1 -List to see the ids." -ForegroundColor Red
        exit 2
    }
}

$LocalPets = $null
if ($PSScriptRoot) {
    $candidate = Join-Path $PSScriptRoot $SourceDirName
    if (Test-Path -LiteralPath $candidate -PathType Container) {
        $LocalPets = (Resolve-Path -LiteralPath $candidate).Path
    }
}
$Source = if ($LocalPets) { "local $LocalPets" } else { "remote $RemoteBase" }

Write-Host "Installing $($Pets.Count) pet(s) into $PetsDir  (from $Source)"
New-Item -ItemType Directory -Force -Path $PetsDir | Out-Null

foreach ($id in $Pets) {
    $folder = if ($V1) { "$id-v1" } else { $id }
    $dest = Join-Path $PetsDir $folder
    $staging = Join-Path ([IO.Path]::GetTempPath()) ("retro-codex-pets-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Force -Path $staging | Out-Null
    try {
        $files = @('pet.json', 'spritesheet.webp')
        $hasV1Export = $false
        if ($LocalPets) {
            $petDir = Join-Path $LocalPets $id
            foreach ($name in $files) {
                Copy-Item -LiteralPath (Join-Path $petDir $name) -Destination (Join-Path $staging $name)
            }
            if (-not $V1) {
                $v1 = Join-Path $petDir 'spritesheet-v1.webp'
                if (Test-Path -LiteralPath $v1) {
                    Copy-Item -LiteralPath $v1 -Destination (Join-Path $staging 'spritesheet-v1.webp')
                    $hasV1Export = $true
                }
            }
        } else {
            foreach ($name in $files) {
                Invoke-WebRequest -UseBasicParsing -Uri "$RemoteBase/$id/$name" -OutFile (Join-Path $staging $name)
            }
            if (-not $V1) {
                try {
                    Invoke-WebRequest -UseBasicParsing -Uri "$RemoteBase/$id/spritesheet-v1.webp" `
                        -OutFile (Join-Path $staging 'spritesheet-v1.webp')
                    $hasV1Export = $true
                } catch {
                    # Optional: PET_REF may point at an older tag without the V1 export.
                    $v1Path = Join-Path $staging 'spritesheet-v1.webp'
                    if (Test-Path -LiteralPath $v1Path) { Remove-Item -LiteralPath $v1Path -Force }
                }
            }
        }

        $was = if (Test-Path -LiteralPath $dest) { 'replaced' } else { 'installed' }
        if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
        Move-Item -LiteralPath $staging -Destination $dest
        if ($V1) {
            Write-Host "  $was $folder"
        } elseif ($hasV1Export) {
            Write-Host "  $was $folder + spritesheet-v1.webp"
        } else {
            Write-Host "  $was $folder"
        }
    } catch {
        if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force }
        throw
    }
}

Write-Host ""
if ($V1) {
    Write-Host "Installed standalone V1 fallback builds as <id>-v1 (nine standard animations, no look directions)."
    Write-Host "Open ChatGPT/Codex, go to Settings > Pets, refresh, and pick the '<name> (V1)' entry."
} else {
    Write-Host "Open ChatGPT/Codex and pick one under Settings > Pets, or type /pet."
    Write-Host "For ChatGPT web's Upload pet picker, upload $PetsDir\<id>\spritesheet-v1.webp (1536x1872)."
}
