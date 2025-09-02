param(
  [string]$Config = "configs/spinexr_sparse_rcnn.py",
  [string]$WorkDir = "runs/sparse_rcnn",
  [int]$MaxEpochs = 12,
  [int]$TensorBoardPort = 6006,
  [int]$MaxImagesForVis = 24
)

$wd = (Resolve-Path ".").Path
$envPy = Join-Path $env:USERPROFILE 'anaconda3\envs\spine310\python.exe'
if (Test-Path $envPy) { $py = $envPy } else { $py = 'python' }

$trainLine = "cd '$wd'; .\\scripts\\train.ps1 -Config '$Config' -WorkDir '$WorkDir' -MaxEpochs $MaxEpochs"
$tbLine = "cd '$wd'; & '$py' -m tensorboard --logdir '$WorkDir' --port $TensorBoardPort"
 $watchLine = "cd '$wd'; .\\scripts\\watch_best.ps1 -Config '$Config' -WorkDir '$WorkDir' -ImgDir 'data\\spinexr\\images\\val' -OutDir 'runs\\infer_vis_best' -MaxImages $MaxImagesForVis"

Start-Process powershell.exe -ArgumentList @('-NoExit','-NoLogo','-Command', $trainLine)
Start-Process powershell.exe -ArgumentList @('-NoExit','-NoLogo','-Command', $tbLine)
Start-Process powershell.exe -ArgumentList @('-NoExit','-NoLogo','-Command', $watchLine)
Write-Host "Launched training + TensorBoard (port $TensorBoardPort)."
