import argparse
from pathlib import Path

import numpy as np
import re
import pydicom
import cv2


def window_image(img: np.ndarray, center: float, width: float, invert: bool = False) -> np.ndarray:
    low = center - width / 2
    high = center + width / 2
    img = np.clip(img, low, high)
    img = (img - low) / max(width, 1e-5)
    img = (img * 255.0).astype(np.uint8)
    if invert:
        img = 255 - img
    return img


def _parse_float(val):
    if val is None:
        return None
    try:
        # pydicom MultiValue
        if isinstance(val, (list, tuple)):
            return float(val[0])
        from pydicom.multival import MultiValue  # type: ignore
        if isinstance(val, MultiValue):
            return float(val[0])
        # already numeric
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val)
        m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)
        if m:
            return float(m.group(0))
        return None
    except Exception:
        return None


def dcm_to_png(dcm_path: Path, out_path: Path):
    ds = pydicom.dcmread(str(dcm_path), force=True)
    arr = ds.pixel_array.astype(np.float32)

    slope = _parse_float(getattr(ds, 'RescaleSlope', 1.0)) or 1.0
    intercept = _parse_float(getattr(ds, 'RescaleIntercept', 0.0)) or 0.0
    arr = arr * slope + intercept

    invert = str(getattr(ds, 'PhotometricInterpretation', '')).upper() == 'MONOCHROME1'

    wc = _parse_float(getattr(ds, 'WindowCenter', None))
    ww = _parse_float(getattr(ds, 'WindowWidth', None))

    if wc is not None and ww is not None and ww > 0:
        img8 = window_image(arr, wc, ww, invert=invert)
    else:
        # fallback: min-max normalize
        mn, mx = float(np.min(arr)), float(np.max(arr))
        if mx > mn:
            img8 = ((arr - mn) / (mx - mn) * 255.0).astype(np.uint8)
        else:
            img8 = np.zeros_like(arr, dtype=np.uint8)
        if invert:
            img8 = 255 - img8

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in-dir', required=True, help='Folder containing DICOM files')
    ap.add_argument('--out-dir', required=True, help='Output folder for PNGs')
    ap.add_argument('--ext', default='.png', help='Image extension to use (default: .png)')
    ap.add_argument('--limit', type=int, default=0, help='Limit number of files (0 = no limit)')
    args = ap.parse_args()

    in_dir = Path(args.in_dir)
    out_dir = Path(args.out_dir)

    count = 0
    for dcm in in_dir.iterdir():
        if not dcm.is_file():
            continue
        if dcm.suffix.lower() not in {'.dcm', '.dicom'}:
            continue
        out_path = out_dir / (dcm.stem + args.ext)
        if out_path.exists():
            continue
        try:
            dcm_to_png(dcm, out_path)
            count += 1
            if count % 100 == 0:
                print(f'Converted {count} files...')
        except Exception as e:
            print('Failed:', dcm.name, e)
        if args.limit and count >= args.limit:
            break
    print('Done. Converted:', count)


if __name__ == '__main__':
    main()
