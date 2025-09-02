import json
from pathlib import Path
import argparse


def ensure_info(p: Path) -> bool:
    data = json.loads(p.read_text(encoding='utf-8'))
    changed = False
    if 'info' not in data:
        data['info'] = {'description': 'VinDr-SpineXR detection', 'version': '1.0', 'year': 2025}
        changed = True
    if 'licenses' not in data:
        data['licenses'] = []
        changed = True
    if changed:
        p.write_text(json.dumps(data), encoding='utf-8')
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+', help='COCO JSON files to patch')
    args = ap.parse_args()
    for s in args.paths:
        p = Path(s)
        if not p.exists():
            print('Missing:', p)
            continue
        changed = ensure_info(p)
        print(('Patched' if changed else 'OK') + ':', p)


if __name__ == '__main__':
    main()

