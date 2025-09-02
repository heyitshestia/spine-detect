import argparse
import json
from pathlib import Path
import shutil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--coco-json', required=True)
    ap.add_argument('--from-dir', required=True)
    ap.add_argument('--to-dir', required=True)
    ap.add_argument('--copy', action='store_true', help='Copy instead of move')
    args = ap.parse_args()

    src = json.loads(Path(args.coco_json).read_text(encoding='utf-8'))
    from_dir = Path(args.from_dir)
    to_dir = Path(args.to_dir)
    to_dir.mkdir(parents=True, exist_ok=True)

    n_ok = 0
    n_missing = 0
    for img in src.get('images', []):
        fn = img['file_name']
        src_path = from_dir / fn
        dst_path = to_dir / fn
        if not src_path.exists():
            print('Missing:', src_path)
            n_missing += 1
            continue
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        if args.copy:
            shutil.copy2(src_path, dst_path)
        else:
            shutil.move(src_path, dst_path)
        n_ok += 1
    print('Moved' if not args.copy else 'Copied', n_ok, 'images;', 'missing', n_missing)


if __name__ == '__main__':
    main()

