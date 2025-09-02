# Create folders
mkdir -Force .\configs, .\scripts, .\runs, .\data\spinexr\images\train, .\data\spinexr\images\val, .\data\spinexr\images\test, .\data\spinexr\annotations | Out-Null

# Optional conda (uncomment if you use conda)
# conda create -n spine python=3.10 -y
# conda activate spine

Write-Host "Installing PyTorch (CUDA 12.1 build)..." -ForegroundColor Cyan
python -m pip install --upgrade pip
python -m pip install --index-url https://download.pytorch.org/whl/cu121 torch torchvision

Write-Host "Installing MMDetection stack via OpenMIM..." -ForegroundColor Cyan
python -m pip install -U openmim
python -m mim install "mmengine>=0.10.0"
python -m mim install "mmcv>=2.0.0"
python -m mim install mmdet

Write-Host "Installing extras..." -ForegroundColor Cyan
python -m pip install opencv-python albumentations pycocotools tensorboard rich tqdm jsonschema pydicom

Write-Host "Running sanity check..." -ForegroundColor Cyan
python .\scripts\sanity_check.py
