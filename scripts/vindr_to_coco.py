import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import cv2


"""
Generic CSV -> COCO converter for object detection.

Expected CSV columns (case-insensitive, flexible):
- image/file_name/filename/file/image_id: image name (relative to --images-root). If 'image_id' is used, '.png' is appended by default or per --image-ext.
- xmin, ymin, xmax, ymax: bounding box corners in pixels
- class/category/label/lesion_type: class name string

Optional columns:
- width, height: image size; if missing, size is read from image
- id: per-annotation id (otherwise auto-assigned)
"""


def norm_key(k: str):
    return k.strip().lower().replace(' ', '').replace('-', '').replace('_', '')


def load_csv(path: Path):
    rows = []
    with path.open('r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({norm_key(k): v for k, v in r.items()})
    return rows


def to_float(x):
    try:
        return float(x)
    except Exception:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--images-root', required=True, help='Folder with images')
    ap.add_argument('--in-csv', required=True, help='Annotations CSV')
    ap.add_argument('--out-json', required=True, help='Output COCO JSON')
    ap.add_argument('--image-ext', default='.png', help='Extension to append when CSV uses image_id (default: .png)')
    args = ap.parse_args()

    images_root = Path(args.images_root)
    rows = load_csv(Path(args.in_csv))

    # Collect classes
    classes = []
    class2id = {}
    for r in rows:
        cname = (
            r.get('class')
            or r.get('category')
            or r.get('label')
            or r.get('lesiontype')
            or r.get('lesion')
        )
        if cname is None:
            raise ValueError('CSV missing class/category/label/lesion_type column')
        cname = str(cname).strip()
        if cname not in class2id:
            class2id[cname] = len(class2id) + 1  # COCO category ids start at 1
            classes.append(cname)

    # Group by image
    by_image = defaultdict(list)
    for r in rows:
        img_name = (
            r.get('image')
            or r.get('filename')
            or r.get('file')
            or r.get('file_name')  # in case upstream rows were not normalized
            or r.get('imageid')
        )
        if not img_name:
            raise ValueError('CSV missing image/file_name/image_id column')
        # Append extension if this looks like a bare id
        if '.' not in str(img_name) and r.get('imageid') is not None:
            img_name = str(img_name) + args.image_ext
        by_image[img_name].append(r)

    images = []
    annotations = []
    ann_id = 1
    image_id_map = {}

    for img_id, (img_name, group) in enumerate(by_image.items(), start=1):
        img_path = images_root / img_name
        # get size
        width = group[0].get('width')
        height = group[0].get('height')
        if width is None or height is None:
            im = cv2.imread(str(img_path))
            if im is None:
                print('Warn: missing/unreadable image, skip:', img_path)
                continue
            h, w = im.shape[:2]
        else:
            w, h = int(float(width)), int(float(height))

        images.append({
            'id': img_id,
            'file_name': img_name,
            'width': w,
            'height': h,
        })
        image_id_map[img_name] = img_id

        for r in group:
            xmin = to_float(r.get('xmin'))
            ymin = to_float(r.get('ymin'))
            xmax = to_float(r.get('xmax'))
            ymax = to_float(r.get('ymax'))
            # clip
            xmin = max(0.0, min(xmin, w - 1))
            ymin = max(0.0, min(ymin, h - 1))
            xmax = max(xmin, min(xmax, w - 1))
            ymax = max(ymin, min(ymax, h - 1))
            bw = max(0.0, xmax - xmin)
            bh = max(0.0, ymax - ymin)

            cname = str((
                r.get('class')
                or r.get('category')
                or r.get('label')
                or r.get('lesiontype')
                or r.get('lesion')
            )).strip()
            cid = class2id[cname]

            annotations.append({
                'id': ann_id,
                'image_id': img_id,
                'category_id': cid,
                'bbox': [xmin, ymin, bw, bh],
                'area': bw * bh,
                'iscrowd': 0,
            })
            ann_id += 1

    categories = [{'id': cid, 'name': name} for name, cid in class2id.items()]

    coco = {
        'info': {
            'description': 'VinDr-SpineXR detection',
            'version': '1.0',
            'year': 2025,
        },
        'licenses': [],
        'images': images,
        'annotations': annotations,
        'categories': categories,
    }

    out_path = Path(args.out_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(coco), encoding='utf-8')
    print('Wrote', out_path)


if __name__ == '__main__':
    main()
