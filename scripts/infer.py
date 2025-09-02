import argparse
from pathlib import Path

import mmcv
from mmdet.apis import init_detector, inference_detector


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--config', default='configs/spinexr_sparse_rcnn.py')
    p.add_argument('--checkpoint', default='runs/sparse_rcnn/latest.pth')
    p.add_argument('--img-dir', default='data/spinexr/images/val')
    p.add_argument('--out-dir', default='runs/infer_vis')
    p.add_argument('--score-thr', type=float, default=0.3)
    p.add_argument('--max-images', type=int, default=0, help='Limit number of images (0 = all)')
    return p.parse_args()


def main():
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    model = init_detector(args.config, args.checkpoint, device='cuda' if mmcv.is_cuda_available() else 'cpu')

    img_dir = Path(args.img_dir)
    img_paths = [p for p in img_dir.iterdir() if p.suffix.lower() in {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}]
    if args.max_images and len(img_paths) > args.max_images:
        img_paths = img_paths[: args.max_images]

    for img_path in img_paths:
        result = inference_detector(model, str(img_path))
        vis = model.visualize(str(img_path), result, score_thr=args.score_thr)
        out_path = out_dir / img_path.name
        vis.imwrite(str(out_path))
        print('Wrote', out_path)


if __name__ == '__main__':
    main()
