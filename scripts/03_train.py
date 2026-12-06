import argparse
import shutil
from pathlib import Path

from ultralytics import YOLO

ROOT = Path("/content")
DATA_YAML = ROOT / "configs" / "cardd_rfs.yaml"
MODEL_DIR = ROOT / "models"

# Settings shared by all five runs
COMMON = dict(
    epochs=50,
    device=0,
    workers=2,
    optimizer="AdamW",
    lr0=0.001,
    lrf=0.01,
    cos_lr=True,
    weight_decay=0.0005,
    warmup_epochs=3,
    box=7.5,
    cls=0.5,
    dfl=1.5,
    mosaic=1.0,
    mixup=0.15,
    copy_paste=0.25,
    scale=0.6,
    degrees=12.0,
    shear=2.5,
    perspective=0.0008,
    translate=0.15,
    hsv_h=0.02,
    hsv_s=0.8,
    hsv_v=0.5,
    fliplr=0.5,
    close_mosaic=10,
    patience=20,
    save=True,
    exist_ok=True,
    seed=42,
)

# Per-model differences (weights, image size, batch, run name, overrides)
RUNS = {
    "yolo11s": dict(weights="yolo11s-seg.pt", imgsz=640, batch=16,
                    name="cardd_rfs"),
    "yolo11m": dict(weights="yolo11m-seg.pt", imgsz=640, batch=8,
                    name="cardd_yolo11m"),
    "yolo26m": dict(weights="yolo26m-seg.pt", imgsz=640, batch=16,
                    name="cardd_rfs_yolo26m"),
    "yolo26x": dict(weights="yolo26x-seg.pt", imgsz=640, batch=2,
                    name="cardd_rfs_yolo26x_lowmem",
                    overrides=dict(amp=True, cache=False, rect=False,
                                   mosaic=0.5, mixup=0.0, copy_paste=0.0,
                                   scale=0.4, degrees=10.0, shear=2.0,
                                   perspective=0.0005, translate=0.1,
                                   hsv_s=0.7, hsv_v=0.4, save_period=5)),
    "yolo26m_960": dict(weights="yolo26m-seg.pt", imgsz=960, batch=8,
                        name="cardd_rfs_yolo26m_960"),
}


def train(key: str, project: str):
    cfg = RUNS[key]
    args = {**COMMON, **cfg.get("overrides", {})}
    model = YOLO(cfg["weights"])
    model.train(
        data=str(DATA_YAML),
        imgsz=cfg["imgsz"],
        batch=cfg["batch"],
        project=project,
        name=cfg["name"],
        **args,
    )

    best = Path(project) / cfg["name"] / "weights" / "best.pt"
    if best.exists():
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        final = MODEL_DIR / f"best_cardd_{key}_seg.pt"
        shutil.copy2(best, final)
        print(f"Best weights copied to {final}")
    else:
        print("Training ended but best.pt was not found.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, choices=RUNS.keys())
    parser.add_argument("--project", default=str(ROOT / "runs"),
                        help="Where run folders are saved (use a Drive path to survive disconnects)")
    a = parser.parse_args()
    train(a.model, a.project)