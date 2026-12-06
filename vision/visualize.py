"""
vision/visualize.py

Draws coloured masks and labels on the image.
Expects `damages` as produced by vision/detector.py and a matching list of
boolean masks (same order, same size as the image).
"""
import cv2
import numpy as np

CLASS_COLORS = {  # BGR, same colours as the Colab utils.py
    0: (255, 100, 50),   # dent
    1: (0, 0, 255),      # scratch
    2: (0, 165, 255),    # crack
    3: (255, 255, 0),    # glass shatter
    4: (255, 0, 255),    # lamp broken
    5: (0, 255, 255),    # tire flat
}


def draw_damages(img: np.ndarray, masks: list, damages: list,
                 alpha: float = 0.45) -> np.ndarray:
    overlay = img.copy()
    for mask, d in zip(masks, damages):
        overlay[mask] = CLASS_COLORS[d["class_id"]]
    out = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)

    # labels are drawn after blending so the text stays sharp
    for d in damages:
        x1, y1 = d["bbox"][0], d["bbox"][1]
        label = f'{d["type"]} {d["confidence"]:.2f}'
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
        top = max(y1, th + 8)
        cv2.rectangle(out, (x1, top - th - 8), (x1 + tw + 8, top), (0, 0, 0), -1)
        cv2.putText(out, label, (x1 + 4, top - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
    return out