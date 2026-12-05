<#
.SYNOPSIS
    Builds Lecture Studio as a Windows desktop app with `flet build windows`.

.DESCRIPTION
    Run from anywhere on Windows:
        powershell -ExecutionPolicy Bypass -File scripts\build_windows.ps1
    Steps: check tools -> install uv if missing -> sync Python 3.14 + dev deps
    -> run flet build windows -> copy the result to dist\.

    Requirements (checked below):
      - Windows 10/11 x64
      - Git (optional, only for updating the repo)
      - Flutter SDK on PATH        https://docs.flutter.dev/get-started/install/windows
      - Visual Studio 2022 with the "Desktop development with C++" workload
#>
[CmdletBinding()]
param(
    [switch]$Zip
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Write-Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

# 1. Tooling checks ---------------------------------------------------------
Write-Step "Checking prerequisites"

if (-not [Environment]::Is64BitOperatingSystem) {
    throw "A 64-bit version of Windows is required."
}

if (-not (Get-Command flutter -ErrorAction SilentlyContinue)) {
    throw "Flutter SDK not found on PATH. Install it from https://docs.flutter.dev/get-started/install/windows and reopen this terminal."
}
flutter --version | Select-Object -First 1 | Write-Host

$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$hasCpp = $false
if (Test-Path $vswhere) {
    $vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    $hasCpp = [bool]$vs
}
if (-not $hasCpp) {
    throw "Visual Studio C++ build tools not found. Install Visual Studio 2022 with the 'Desktop development with C++' workload."
}
Write-Host "Visual Studio C++ tools: OK"

# 2. uv (manages Python 3.14 and dependencies) ------------------------------
Write-Step "Preparing uv"
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
uv --version

# 3. Python 3.14 + dependencies ---------------------------------------------
Write-Step "Installing Python 3.14 and dependencies"
uv python install 3.14
uv sync --group dev --python 3.14
if ($LASTEXITCODE -ne 0) { throw "uv sync failed." }

# 4. Build ------------------------------------------------------------------
Write-Step "Building Windows app (flet build windows)"
# Force UTF-8 so Flutter's "√" output doesn't crash on the Windows cp1252 console.
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$buildArgs = @('build', 'windows', '-v', '--yes', '--no-rich-output')
uv run flet @buildArgs
if ($LASTEXITCODE -ne 0) { throw "flet build windows failed." }

# 5. Collect output ---------------------------------------------------------
$buildDir = Join-Path $root 'build\windows'
if (-not (Test-Path $buildDir)) { throw "Expected build output at $buildDir was not created." }

Write-Step "Collecting output"
$dist = Join-Path $root 'dist'
if (Test-Path $dist) { Remove-Item $dist -Recurse -Force }
New-Item -ItemType Directory -Path $dist | Out-Null
Copy-Item (Join-Path $buildDir '*') -Destination $dist -Recurse -Force

if ($Zip) {
    $zipPath = Join-Path $dist 'LectureStudio-windows.zip'
    Compress-Archive -Path (Join-Path $buildDir '*') -DestinationPath $zipPath -Force
    Write-Host "Zip: $zipPath"
}

$exe = Get-ChildItem $dist -Filter *.exe -File | Select-Object -First 1
Write-Host "`nBuild complete." -ForegroundColor Green
if ($exe) { Write-Host "Run: $($exe.FullName)" }
