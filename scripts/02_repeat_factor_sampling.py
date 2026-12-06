from pathlib import Path
from collections import Counter
import math
import shutil
import yaml


root = Path("/content")
labels_dir = root / "data" / "yolo" / "labels" / "train"
images_dir = root / "data" / "yolo" / "images" / "train"
output_dir = root / "data" / "yolo_rfs"


class_names = ["dent", "scratch", "crack", "glass shatter", "lamp broken", "tire flat"]


T = 0.20

def get_class_frequency(labels_dir: Path):
    class_image_count = Counter()
    total_images = 0

    for label_file in labels_dir.glob("*.txt"):
        total_images += 1
        classes_in_image = set()
        with open(label_file) as f:
            for line in f:
                if line.strip():
                    classes_in_image.add(int(line.split()[0]))
        for cls_id in classes_in_image:
            class_image_count[cls_id] += 1

    freq = {i: class_image_count[i] / total_images if total_images > 0 else 0.0
            for i in range(len(class_names))}
    return freq, total_images


def compute_repeat_factors(labels_dir: Path, t: float = 0.001):
    freq, total_images = get_class_frequency(labels_dir)

    print("\nClass Image Frequency:")
    print("-" * 55)
    for i, name in enumerate(class_names):
        print(f"{i}: {name:<15} → freq = {freq[i]:.4f}")

    r_c = {i: max(1.0, math.sqrt(t / f)) if f > 0 else 1.0 for i, f in freq.items()}

    print("\nCategory Repeat Factors r(c):")
    print("-" * 55)
    for i, name in enumerate(class_names):
        print(f"{i}: {name:<15} → r(c) = {r_c[i]:.2f}")

    image_repeat = {}
    for label_file in labels_dir.glob("*.txt"):
        classes_in_image = set()
        with open(label_file) as f:
            for line in f:
                if line.strip():
                    classes_in_image.add(int(line.split()[0]))

        if not classes_in_image:
            image_repeat[label_file.stem] = 1
        else:
            max_r = max(r_c[c] for c in classes_in_image)
            image_repeat[label_file.stem] = math.ceil(max_r)

    return image_repeat


def create_oversampled_dataset(image_repeat: dict):
    out_img = output_dir / "images" / "train"
    out_lbl = output_dir / "labels" / "train"
    out_img.mkdir(parents=True, exist_ok=True)
    out_lbl.mkdir(parents=True, exist_ok=True)

    total_new = 0
    print("\nCreating oversampled dataset...")

    for stem, repeat in image_repeat.items():
        src_img = None
        for ext in [".jpg", ".png", ".jpeg", ".JPG", ".PNG"]:
            candidate = images_dir / f"{stem}{ext}"
            if candidate.exists():
                src_img = candidate
                break
        if src_img is None:
            continue

        src_lbl = labels_dir / f"{stem}.txt"

        for i in range(repeat):
            new_stem = f"{stem}_rfs{i}" if i > 0 else stem
            shutil.copy2(src_img, out_img / f"{new_stem}{src_img.suffix}")
            shutil.copy2(src_lbl, out_lbl / f"{new_stem}.txt")
            total_new += 1

    print(f"Original images : {len(image_repeat)}")
    print(f"After RFS       : {total_new}")
    return total_new


def main():
    print("=" * 60)
    print("Repeat Factor Sampling")
    print("=" * 60)

    if not labels_dir.exists():
        raise FileNotFoundError("Please run conversion script first!")

    image_repeat = compute_repeat_factors(labels_dir, t=T)
    create_oversampled_dataset(image_repeat)

    yaml_content = {
        "path": str(output_dir.resolve()),
        "train": "images/train",
        "val": str((root / "data" / "yolo" / "images" / "val").resolve()),
        "test": str((root / "data" / "yolo" / "images" / "test").resolve()),
        "names": {i: name for i, name in enumerate(class_names)}
    }

    yaml_path = root / "configs" / "cardd_rfs.yaml"
    with open(yaml_path, "w") as f:
        yaml.dump(yaml_content, f, default_flow_style=False)

    print(f"\nConfig saved → {yaml_path}")


if __name__ == "__main__":
    main()