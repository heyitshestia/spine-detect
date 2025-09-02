param(
  [string]$Config = "configs/spinexr_sparse_rcnn.py",
  [string]$WorkDir = "runs/sparse_rcnn",
  [int]$MaxEpochs = 12,
  [switch]$Resume,
  [string]$LogFile = ""
)

$cfgOpts = "train_cfg.max_epochs=$MaxEpochs"

# Use env python if present for stability
$envPy = Join-Path $env:USERPROFILE 'anaconda3\envs\spine310\python.exe'
if (Test-Path $envPy) {
  $py = $envPy
} else {
  $py = 'python'
}

$args = @('-m','mim','train','mmdet', $Config, '--work-dir', $WorkDir, '--cfg-options', $cfgOpts)
if ($Resume) {
  $latest = Get-ChildItem -Path $WorkDir -Filter *.pth -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if ($null -ne $latest) {
    Write-Host "Resuming from:" $latest.FullName -ForegroundColor Green
    # mmdet 3.2 CLI expects --resume [CKPT]
    $args += @('--resume', $latest.FullName)
  } else {
    Write-Host "No checkpoint found in $WorkDir; starting fresh (no --resume)." -ForegroundColor Yellow
  }
}

Write-Host "Using Python:" $py -ForegroundColor Cyan
Write-Host "Launching:" ($py + ' ' + ($args -join ' ')) -ForegroundColor Cyan

# Ensure workdir exists and set up live log
New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
if (-not $LogFile -or $LogFile -eq "") { $LogFile = Join-Path $WorkDir 'console.log' }

# Force unbuffered Python so logs stream line-by-line and quiet noisy warnings
$env:PYTHONUNBUFFERED = "1"
# Keep warnings quiet without tripping parsing
$env:PYTHONWARNINGS = "ignore"

Write-Host "Streaming console output to:" $LogFile -ForegroundColor Yellow

# Run and tee stdout/stderr to file while displaying live
& $py @args 2>&1 | Tee-Object -FilePath $LogFile -Append

$exit = $LASTEXITCODE
if ($exit -ne 0) {
  Write-Host "Train exited with code $exit. Last 50 lines:" -ForegroundColor Red
  Get-Content -Path $LogFile -Tail 50
  exit $exit
}
