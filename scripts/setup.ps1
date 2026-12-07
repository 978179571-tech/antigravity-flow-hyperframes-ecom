param(
    [switch]$InstallPlugin,
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$VenvDir = Join-Path $RepoRoot ".venv"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"

Write-Host "=== Antigravity Flow + HyperFrames E-Com Setup (Windows) ===" -ForegroundColor Cyan

# 1. Environment audit
Write-Host "`n[1/4] Checking core dependencies..." -ForegroundColor Yellow
$checks = @(
    @{ Name = "Node.js"; Cmd = "node"; Args = "--version" },
    @{ Name = "FFmpeg"; Cmd = "ffmpeg"; Args = "-version" },
    @{ Name = "Python"; Cmd = $PythonExe; Args = "--version" }
)
foreach ($c in $checks) {
    if (Get-Command $c.Cmd -ErrorAction SilentlyContinue) {
        $ver = (& $c.Cmd $c.Args 2>&1 | Select-Object -First 1)
        Write-Host "  [OK] $($c.Name): $ver" -ForegroundColor Green
    } else {
        Write-Host "  [MISSING] $($c.Name) not found on PATH." -ForegroundColor Red
    }
}

# 2. Create venv & install Python requirements
Write-Host "`n[2/4] Setting up Python virtual environment (.venv)..." -ForegroundColor Yellow
if (-not (Test-Path $VenvPy)) {
    & $PythonExe -m venv $VenvDir
}
& $VenvPy -m pip install --upgrade pip | Out-Null
& $VenvPy -m pip install -r (Join-Path $RepoRoot "requirements.txt")
Write-Host "  [OK] Python venv ready: $VenvPy" -ForegroundColor Green

# 3. Audit Antigravity companions & CJK font
Write-Host "`n[3/4] Checking Antigravity companions and CJK font..." -ForegroundColor Yellow
$FlowPlugin = Join-Path $HOME ".gemini\config\plugins\antigravity-flow"
if (Test-Path $FlowPlugin) {
    Write-Host "  [OK] antigravity-flow plugin found." -ForegroundColor Green
} else {
    Write-Host "  [INFO] antigravity-flow plugin not found at $FlowPlugin" -ForegroundColor DarkYellow
    Write-Host "         Install from: https://github.com/WeZZard/antigravity-flow" -ForegroundColor DarkYellow
}

$FontPath = "C:\Windows\Fonts\NotoSansSC-VF.ttf"
if (Test-Path $FontPath) {
    Write-Host "  [OK] NotoSansSC-VF.ttf found." -ForegroundColor Green
} else {
    Write-Host "  [INFO] NotoSansSC-VF.ttf not found in C:\Windows\Fonts\." -ForegroundColor DarkYellow
    Write-Host "         Download free font from: https://fonts.google.com/noto/specimen/Noto+Sans+SC" -ForegroundColor DarkYellow
    Write-Host "         Or set env AGY_ECOM_FONT to any local .ttf/.otf CJK font." -ForegroundColor DarkYellow
}

# 4. Optional plugin install into ~/.gemini/config/plugins/
if ($InstallPlugin) {
    Write-Host "`n[4/4] Installing plugin into Antigravity global plugins..." -ForegroundColor Yellow
    $StandaloneSkill = Join-Path $HOME ".gemini\config\skills\antigravity-flow-hyperframes-ecom"
    if (Test-Path $StandaloneSkill) {
        Write-Host "  [WARN] Existing standalone skill detected at: $StandaloneSkill" -ForegroundColor DarkYellow
        Write-Host "         Remove or archive it if you want to avoid duplicate skill discovery." -ForegroundColor DarkYellow
    }
    $TargetDir = Join-Path $HOME ".gemini\config\plugins\antigravity-flow-hyperframes-ecom"
    New-Item -ItemType Directory -Force $TargetDir | Out-Null
    Copy-Item (Join-Path $RepoRoot "plugin.json") $TargetDir -Force
    Copy-Item (Join-Path $RepoRoot "README.md") $TargetDir -Force
    Copy-Item (Join-Path $RepoRoot "assets") $TargetDir -Recurse -Force
    Copy-Item (Join-Path $RepoRoot "skills") $TargetDir -Recurse -Force
    Write-Host "  [OK] Plugin installed at: $TargetDir" -ForegroundColor Green
    Write-Host "  [TIP] Set AGY_ECOM_PYTHON=$VenvPy in your user environment for zero-config audio scripts." -ForegroundColor Cyan
} else {
    Write-Host "`n[4/4] Skipped plugin copy (pass -InstallPlugin to install into ~/.gemini/config/plugins/)." -ForegroundColor Cyan
    Write-Host "  [TIP] Export AGY_ECOM_PYTHON=$VenvPy to use this venv from any directory." -ForegroundColor Cyan
}
