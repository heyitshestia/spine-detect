import argparse
import json
import random
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--coco-in', required=True)
    ap.add_argument('--coco-train', required=True)
    ap.add_argument('--coco-val', required=True)
    ap.add_argument('--val-fraction', type=float, default=0.15)
    ap.add_argument('--seed', type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)

    src = json.loads(Path(args.coco_in).read_text(encoding='utf-8'))
    images = src['images']
    anns = src.get('annotations', [])
    cats = src.get('categories', [])

    image_ids = [img['id'] for img in images]
    random.shuffle(image_ids)
    n_val = max(1, int(len(image_ids) * args.val_fraction))
    val_ids = set(image_ids[:n_val])
    train_ids = set(image_ids[n_val:])

    tr_images = [img for img in images if img['id'] in train_ids]
    va_images = [img for img in images if img['id'] in val_ids]

    tr_anns = [a for a in anns if a['image_id'] in train_ids]
    va_anns = [a for a in anns if a['image_id'] in val_ids]

    info = src.get('info', {'description': 'VinDr-SpineXR detection', 'version': '1.0', 'year': 2025})
    licenses = src.get('licenses', [])
    out_tr = {'info': info, 'licenses': licenses, 'images': tr_images, 'annotations': tr_anns, 'categories': cats}
    out_va = {'info': info, 'licenses': licenses, 'images': va_images, 'annotations': va_anns, 'categories': cats}

    Path(args.coco_train).parent.mkdir(parents=True, exist_ok=True)
    Path(args.coco_val).parent.mkdir(parents=True, exist_ok=True)

    Path(args.coco_train).write_text(json.dumps(out_tr), encoding='utf-8')
    Path(args.coco_val).write_text(json.dumps(out_va), encoding='utf-8')

    print('Wrote train:', args.coco_train, 'images:', len(tr_images), 'anns:', len(tr_anns))
    print('Wrote val:  ', args.coco_val, 'images:', len(va_images), 'anns:', len(va_anns))


if __name__ == '__main__':
    main()
