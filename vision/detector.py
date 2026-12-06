"""
vision/detector.py

ONE job: image in -> structured damage JSON + annotated image out.
Report writing and policy logic live elsewhere (llm/ and rag/).

Run from the project root (not from inside vision/):
    python -m vision.detector data/samples/test1.jpg
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import Union

import cv2
import numpy as np

from vision.severity import overall_severity, severity_for
from vision.visualize import draw_damages

# ---------------------------------------------------------------- settings
MODEL_PATH = Path("models/best_cardd_yolo26m_960_seg.pt")
IMGSZ = 960   # the model was trained at 960, so predict at 960
CONF = 0.25   # starting threshold; tune it from the validation F1 curve

CLASS_NAMES = {
    0: "dent", 1: "scratch", 2: "crack",
    3: "glass shatter", 4: "lamp broken", 5: "tire flat",
}


# ------------------------------------------------------------------ helpers
@lru_cache(maxsize=1)
def load_model(model_path: str):
    from ultralytics import YOLO
    return YOLO(model_path)


def estimate_car_area(image: np.ndarray) -> int:
    """HEURISTIC (same idea as the Colab version): Otsu threshold + largest
    contour. Only a rough guess of the car's pixel area; it fails on
    close-ups, so the output marks it as an estimate."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if np.mean(thresh) > 127:
        thresh = 255 - thresh
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    total = image.shape[0] * image.shape[1]
    if not contours:
        return int(total * 0.55)
    area = cv2.contourArea(max(contours, key=cv2.contourArea))
    return max(int(total * 0.25), min(int(area), int(total * 0.85)))


def _load_image(image: Union[str, Path, np.ndarray]) -> np.ndarray:
    if isinstance(image, np.ndarray):
        return image  # expected in BGR (OpenCV) order
    img = cv2.imread(str(image))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image}")
    return img


# --------------------------------------------------------------- main API
def detect(image, conf: float = CONF, imgsz: int = IMGSZ,
           model_path: Path = MODEL_PATH):
    """Return (report_dict, annotated_bgr_image)."""
    img = _load_image(image)
    h, w = img.shape[:2]
    model = load_model(str(model_path))
    res = model.predict(source=img, imgsz=imgsz, conf=conf,
                        retina_masks=True, verbose=False)[0]

    car_area = estimate_car_area(img)
    damages, masks = [], []
    union = np.zeros((h, w), dtype=bool)

    if res.masks is not None:
        for m, box in zip(res.masks.data, res.boxes):
            mask = m.cpu().numpy()
            if mask.shape != (h, w):
                mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST)
            mb = mask > 0.5
            px = int(mb.sum())
            cls_id = int(box.cls.item())
            name = CLASS_NAMES[cls_id]
            pct_car = 100.0 * px / car_area
            union |= mb
            masks.append(mb)
            damages.append({
                "class_id": cls_id,
                "type": name,
                "confidence": round(float(box.conf.item()), 3),
                "area_pct_of_car_estimate": round(pct_car, 2),
                "area_pct_of_image": round(100.0 * px / (h * w), 2),
                "severity": severity_for(name, pct_car),
                "bbox": [int(v) for v in box.xyxy[0].tolist()],
            })

    # largest first, keeping masks aligned with damages
    order = sorted(range(len(damages)),
                   key=lambda i: damages[i]["area_pct_of_car_estimate"],
                   reverse=True)
    damages = [damages[i] for i in order]
    masks = [masks[i] for i in order]

    # total uses the UNION of masks so overlaps are not double counted
    total_pct = min(100.0, 100.0 * int(union.sum()) / car_area)

    report = {
        "damages": damages,
        "total_affected_area_pct": round(total_pct, 2),
        "overall_severity": overall_severity(damages),
        "car_area_is_estimate": True,
        "settings": {"imgsz": imgsz, "conf": conf, "model": str(model_path)},
    }
    return report, draw_damages(img, masks, damages)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python -m vision.detector <image_path>")
    rep, annotated = detect(sys.argv[1])
    out_path = Path("outputs") / f"{Path(sys.argv[1]).stem}_detected.jpg"
    out_path.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(out_path), annotated)
    print(json.dumps(rep, indent=2))
    print(f"Annotated image saved to {out_path}")