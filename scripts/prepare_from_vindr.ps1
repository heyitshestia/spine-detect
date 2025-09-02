param(
  [string]$RawDir = ".\vindr_spinexr",
  [string]$OutRoot = ".\data\spinexr",
  [double]$ValFraction = 0.15
)

$trainDcm = Join-Path $RawDir 'train_images'
$testDcm  = Join-Path $RawDir 'test_images'
$imgTrain = Join-Path $OutRoot 'images\train'
$imgVal   = Join-Path $OutRoot 'images\val'
$imgTest  = Join-Path $OutRoot 'images\test'
$annDir   = Join-Path $OutRoot 'annotations'
$csvTrain = Join-Path $RawDir 'annotations\train.csv'
$jsonAll  = Join-Path $annDir 'train_full.json'
$jsonTr   = Join-Path $annDir 'train.json'
$jsonVa   = Join-Path $annDir 'val.json'

New-Item -ItemType Directory -Path $imgTrain, $imgVal, $imgTest, $annDir -Force | Out-Null

Write-Host "Converting DICOM -> PNG (train)" -ForegroundColor Cyan
python .\scripts\dicom_to_png.py --in-dir $trainDcm --out-dir $imgTrain

Write-Host "Converting DICOM -> PNG (test)" -ForegroundColor Cyan
python .\scripts\dicom_to_png.py --in-dir $testDcm --out-dir $imgTest

Write-Host "CSV -> COCO (train_full.json)" -ForegroundColor Cyan
python .\scripts\vindr_to_coco.py --images-root $imgTrain --in-csv $csvTrain --out-json $jsonAll --image-ext .png

Write-Host "Split train/val COCO ($ValFraction)" -ForegroundColor Cyan
python .\scripts\split_train_val.py --coco-in $jsonAll --coco-train $jsonTr --coco-val $jsonVa --val-fraction $ValFraction

Write-Host "Move val images to images\\val" -ForegroundColor Cyan
python .\scripts\move_images_from_coco.py --coco-json $jsonVa --from-dir $imgTrain --to-dir $imgVal

Write-Host "Done. Train/val/test images and annotations are ready under $OutRoot" -ForegroundColor Green

