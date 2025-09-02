param(
  [string]$Config = "configs/spinexr_sparse_rcnn.py",
  [string]$WorkDir = "runs/sparse_rcnn",
  [string]$Checkpoint = ""
)

if (-not $Checkpoint -or -not (Test-Path $Checkpoint)) {
  $ckpts = Get-ChildItem -Path $WorkDir -Filter *.pth -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending
  if ($ckpts.Count -gt 0) {
    $Checkpoint = $ckpts[0].FullName
  } else {
    Write-Error "No checkpoint found in $WorkDir. Specify -Checkpoint explicitly."
    exit 1
  }
}

$envPy = Join-Path $env:USERPROFILE 'anaconda3\envs\spine310\python.exe'
if (Test-Path $envPy) { $py = $envPy } else { $py = 'python' }

& $py -m mim test mmdet $Config --checkpoint $Checkpoint --work-dir $WorkDir
