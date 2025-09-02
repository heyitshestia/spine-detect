param(
  [string]$EnvName = 'spine310'
)

Write-Host "Creating conda env $EnvName (Python 3.10)" -ForegroundColor Cyan
conda create -n $EnvName python=3.10 -y

Write-Host "Installing PyTorch (CUDA 12.1) in $EnvName" -ForegroundColor Cyan
conda run -n $EnvName python -m pip install --upgrade pip
conda run -n $EnvName python -m pip install --index-url https://download.pytorch.org/whl/cu121 torch torchvision

Write-Host "Installing OpenMIM + MMDet stack" -ForegroundColor Cyan
conda run -n $EnvName python -m pip install -U openmim
conda run -n $EnvName python -m mim install "mmengine>=0.10.0"
conda run -n $EnvName python -m mim install "mmcv>=2.0.0"
conda run -n $EnvName python -m mim install mmdet

Write-Host "Installing extras" -ForegroundColor Cyan
conda run -n $EnvName python -m pip install opencv-python albumentations pycocotools tensorboard rich tqdm jsonschema pydicom

Write-Host "Sanity check (inside $EnvName)" -ForegroundColor Cyan
conda run -n $EnvName python .\scripts\sanity_check.py

