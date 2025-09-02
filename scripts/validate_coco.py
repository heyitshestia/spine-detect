import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple


def is_finite_number(x) -> bool:
    try:
        return float(x) == float(x) and float(x) not in (float("inf"), float("-inf"))
    except Exception:
        return False


def validate_annotations(data: Dict) -> Tuple[List[Dict], List[str]]:
    images = {img["id"]: img for img in data.get("images", [])}
    anns = data.get("annotations", [])
    invalid: List[Dict] = []
    warnings: List[str] = []

    for ann in anns:
        bbox = ann.get("bbox")
        if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
            invalid.append({"ann": ann, "reason": "bbox missing or wrong length"})
            continue
        x, y, w, h = bbox
        if not all(is_finite_number(v) for v in (x, y, w, h)):
            invalid.append({"ann": ann, "reason": "non-finite bbox values"})
            continue
        if w <= 0 or h <= 0:
            invalid.append({"ann": ann, "reason": f"non-positive size w={w}, h={h}"})
            continue

        img = images.get(ann.get("image_id"))
        if img is None:
            warnings.append(f"annotation id={ann.get('id')} references missing image_id={ann.get('image_id')}")
            continue
        iw, ih = img.get("width"), img.get("height")
        # If image size known, check bounds (soft check; allow boxes partially outside but finite)
        if isinstance(iw, int) and isinstance(ih, int) and iw > 0 and ih > 0:
            if x >= iw or y >= ih:
                warnings.append(
                    f"annotation id={ann.get('id')} bbox starts outside image: x={x}, y={y}, W={iw}, H={ih}"
                )
            if x + w <= 0 or y + h <= 0:
                warnings.append(
                    f"annotation id={ann.get('id')} bbox entirely outside image: x={x}, y={y}, w={w}, h={h}"
                )

    return invalid, warnings


def fix_inplace(data: Dict) -> int:
    """Remove annotations with invalid bboxes (non-finite or non-positive size). Returns removed count."""
    anns = data.get("annotations", [])
    keep = []
    removed = 0
    for ann in anns:
        bbox = ann.get("bbox")
        ok = isinstance(bbox, (list, tuple)) and len(bbox) == 4 and all(is_finite_number(v) for v in bbox) and bbox[2] > 0 and bbox[3] > 0
        if ok:
            keep.append(ann)
        else:
            removed += 1
    data["annotations"] = keep
    return removed


def main():
    ap = argparse.ArgumentParser(description="Validate COCO JSON for invalid bounding boxes; optionally fix by dropping invalid annotations.")
    ap.add_argument("json", type=Path, help="Path to COCO annotations JSON")
    ap.add_argument("--fix-inplace", action="store_true", help="Remove invalid annotations and overwrite file (creates .bak backup)")
    args = ap.parse_args()

    if not args.json.exists():
        raise SystemExit(f"File not found: {args.json}")
    data = json.loads(args.json.read_text(encoding="utf-8"))

    invalid, warnings = validate_annotations(data)
    print(f"Images: {len(data.get('images', []))}")
    print(f"Annotations: {len(data.get('annotations', []))}")
    print(f"Invalid bbox annotations: {len(invalid)}")
    if invalid:
        print("Examples of invalid (first 10):")
        for item in invalid[:10]:
            ann = item["ann"]
            print(f"  id={ann.get('id')} img={ann.get('image_id')} bbox={ann.get('bbox')} reason={item['reason']}")
    print(f"Warnings: {len(warnings)}")
    for w in warnings[:10]:
        print("  ", w)

    if args.fix_inplace and invalid:
        backup = args.json.with_suffix(args.json.suffix + ".bak")
        backup.write_text(json.dumps(data), encoding="utf-8")
        removed = fix_inplace(data)
        args.json.write_text(json.dumps(data), encoding="utf-8")
        print(f"Removed {removed} invalid annotations and wrote back to {args.json} (backup at {backup})")


if __name__ == "__main__":
    main()

