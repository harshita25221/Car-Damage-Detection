import json
import shutil
from pathlib import Path
from tqdm import tqdm

root = Path("/content")
raw = root / "CarDD_release" / "CarDD_COCO"
out = root / "data" / "yolo"

splits = {
    "train": ("train2017", "instances_train2017.json"),
    "val":   ("val2017",   "instances_val2017.json"),
    "test":  ("test2017",  "instances_test2017.json"),
}

class_map = {
    1: 0,  # dent
    2: 1,  # scratch
    3: 2,  # crack
    4: 3,  # glass shatter
    5: 4,  # lamp broken
    6: 5,  # tire flat
}

def coco_to_yolo_seg(img_dir, ann_file, out_img_dir, out_lbl_dir):
    out_img_dir.mkdir(parents=True, exist_ok=True)
    out_lbl_dir.mkdir(parents=True, exist_ok=True)

    with open(ann_file, "r", encoding="utf-8") as f:
        coco = json.load(f)

    images = {img["id"]: img for img in coco["images"]}
    anns_by_img = {}
    for ann in coco["annotations"]:
        anns_by_img.setdefault(ann["image_id"], []).append(ann)

    converted = 0
    for img_id, img_info in tqdm(images.items(), desc=f"Converting {ann_file.name}"):
        file_name = img_info["file_name"]
        src_path = img_dir / file_name

        if not src_path.exists():
            continue

        shutil.copy2(src_path, out_img_dir / file_name)

        h, w = img_info["height"], img_info["width"]
        label_lines = []

        for ann in anns_by_img.get(img_id, []):
            cat_id = ann["category_id"]
            if cat_id not in class_map:
                continue
            cls = class_map[cat_id]

            seg = ann.get("segmentation", [])
            if isinstance(seg, list) and len(seg) > 0 and isinstance(seg[0], list):
                for poly in seg:
                    if len(poly) < 6:
                        continue
                    coords = []
                    for i in range(0, len(poly), 2):
                        x = poly[i] / w
                        y = poly[i+1] / h
                        coords.extend([f"{x:.6f}", f"{y:.6f}"])
                    label_lines.append(f"{cls} " + " ".join(coords))

        lbl_name = Path(file_name).stem + ".txt"
        with open(out_lbl_dir / lbl_name, "w") as f:
            f.write("\n".join(label_lines))

        converted += 1

    print(f"  → Converted {converted} images")

def main():
    print("=" * 60)
    print("RAW path:", raw)
    print("=" * 60)

    if not raw.exists():
        raise FileNotFoundError(f"Dataset not found at {raw}")

    for split, (img_folder, ann_name) in splits.items():
        img_dir = raw / img_folder
        ann_file = raw / "annotations" / ann_name

        if not ann_file.exists() or not img_dir.exists():
            print(f"[Skip] {split}")
            continue

        print(f"\nProcessing {split}...")
        coco_to_yolo_seg(
            img_dir,
            ann_file,
            out / "images" / split,
            out / "labels" / split
        )

    print("\nConversion completed!")

if __name__ == "__main__":
    main()