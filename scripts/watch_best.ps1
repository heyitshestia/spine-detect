param(
  [string]$Config = "configs/spinexr_sparse_rcnn.py",
  [string]$WorkDir = "runs/sparse_rcnn",
  [string]$ImgDir = "data/spinexr/images/val",
  [string]$OutDir = "runs/infer_vis_best",
  [int]$MaxImages = 24
)

$ErrorActionPreference = 'Continue'
$wd = (Resolve-Path ".").Path
$envPy = Join-Path $env:USERPROFILE 'anaconda3\envs\spine310\python.exe'
if (Test-Path $envPy) { $py = $envPy } else { $py = 'python' }

Write-Host "Watching for best checkpoints in" $WorkDir -ForegroundColor Cyan
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

$lastBest = $null

function Invoke-OnBest($ckpt) {
  param([string]$ckpt)
  if (-not (Test-Path $ckpt)) { return }
  if ($ckpt -eq $lastBest) { return }
  $script:lastBest = $ckpt
  Write-Host "Best checkpoint detected:" $ckpt -ForegroundColor Green

  # Quick eval (optional: metrics already computed during training)
  try {
    & $py -m mim test mmdet $Config --checkpoint $ckpt --work-dir $WorkDir | Out-Host
  } catch { Write-Warning "Eval failed: $_" }

  # Quick visualization on a subset
  try {
    & $py .\scripts\infer.py --config $Config --checkpoint $ckpt --img-dir $ImgDir --out-dir $OutDir --score-thr 0.3 --max-images $MaxImages | Out-Host
  } catch { Write-Warning "Infer failed: $_" }
}

function Get-LatestBest() {
  $b = Get-ChildItem -Path $WorkDir -Filter *best*.pth -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if ($b) { return $b.FullName } else { return $null }
}

# Initial check
$initial = Get-LatestBest
if ($initial) { Invoke-OnBest $initial }

# File system watcher for new best checkpoints
$fsw = New-Object System.IO.FileSystemWatcher
$fsw.Path = (Resolve-Path $WorkDir)
$fsw.Filter = '*best*.pth'
$fsw.IncludeSubdirectories = $false
$fsw.EnableRaisingEvents = $true

$action = {
  Start-Sleep -Milliseconds 800
  $ck = Get-LatestBest
  if ($ck) { Invoke-OnBest $ck }
}

$created = Register-ObjectEvent $fsw Created -Action $action
$changed = Register-ObjectEvent $fsw Changed -Action $action
$renamed = Register-ObjectEvent $fsw Renamed -Action $action

Write-Host "watch_best: active. Press Ctrl+C to stop." -ForegroundColor Yellow
while ($true) { Start-Sleep -Seconds 5 }

