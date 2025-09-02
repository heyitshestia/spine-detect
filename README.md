Spine Detect (Sparse R-CNN on VinDr-SpineXR)

Overview
- Train a Sparse R-CNN object detector on the VinDr-SpineXR dataset to detect spine findings.
- Uses MMDetection 3.x with MMEngine and MMCV 2.x.
- Includes scripts to prepare data, validate COCO annotations, train, and monitor.

Setup
- With Conda: `./scripts/setup_conda.ps1` (creates env `spine310` and installs PyTorch CUDA 12.1 + MMDet).
- Or manual: `0_SETUP.ps1` installs dependencies into the active Python.

Data
- Place images under `data/spinexr/images/{train,val,test}` and annotations in `data/spinexr/annotations/{train.json,val.json}`.
- COCO validation: `python scripts/validate_coco.py data/spinexr/annotations/train.json --fix-inplace` (same for val) to remove invalid boxes.

Training
- Default config: `configs/spinexr_sparse_rcnn.py` (36 epochs, TensorBoard enabled via Local/Tensorboard backends).
- Start training: `./scripts/train.ps1 -Config "configs/spinexr_sparse_rcnn.py" -WorkDir "runs/sparse_rcnn" -MaxEpochs 36`.
- Resume from last checkpoint: add `-Resume` (auto-picks latest `*.pth`).
- All console output streams to `runs/sparse_rcnn/console.log`.

All‑in‑one Launcher
- `./scripts/launch_training.ps1` starts training, TensorBoard on port 6006, and a watcher that runs inference on best checkpoint.

Troubleshooting
- Hungarian assignment ValueError: run `scripts/validate_coco.py` to remove zero‑size or non‑finite bboxes.
- Import/registry errors: config preloads MMEngine Visualization backends via `custom_imports`.

Repository
- `.gitignore` excludes datasets (`data/spinexr/images`, `vindr_spinexr/*_images`), checkpoints (`*.pth`), and logs (`runs/`).

