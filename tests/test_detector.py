"""
Tests for the vision part.

The first group tests plain logic and needs no model.
The last test runs the real model on every image in data/samples and checks the
output FORMAT (it cannot check that the damage is correct; look at the annotated
images in outputs/ for that). It is skipped automatically if the weights or
the sample images are missing.
"""
from pathlib import Path

import cv2
import numpy as np
import pytest

from vision import detector
from vision.severity import AREA_THRESHOLDS, LEVELS, overall_severity, severity_for
from vision.visualize import draw_damages

SAMPLES = Path("data/samples")
IMAGES = (sorted(p for p in SAMPLES.iterdir()
                 if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
          if SAMPLES.exists() else [])


# ---------------------------------------------------------------- severity
@pytest.mark.parametrize("name", ["glass shatter", "lamp broken", "tire flat"])
def test_replacement_parts_are_always_high(name):
    assert severity_for(name, 0.01) == "high"


@pytest.mark.parametrize("name", list(AREA_THRESHOLDS))
def test_area_thresholds_give_low_moderate_high(name):
    low, high = AREA_THRESHOLDS[name]
    assert severity_for(name, low - 0.1) == "low"
    assert severity_for(name, (low + high) / 2) == "moderate"
    assert severity_for(name, high + 0.1) == "high"


def test_overall_severity_is_the_worst_one():
    assert overall_severity([]) == "none"
    assert overall_severity([{"severity": "low"}, {"severity": "high"}, {"severity": "moderate"}]) == "high"


# ----------------------------------------------------------------- drawing
def test_draw_keeps_image_size_and_marks_the_damage():
    img = np.zeros((100, 200, 3), np.uint8)
    mask = np.zeros((100, 200), bool)
    mask[10:50, 20:80] = True
    damage = [{"class_id": 0, "type": "dent", "confidence": 0.9,
               "bbox": [20, 10, 80, 50], "severity": "moderate"}]
    out = draw_damages(img, [mask], damage)
    assert out.shape == img.shape
    assert out[30, 50].sum() > 0        # a pixel inside the mask was coloured


# --------------------------------------------------------------- car area
def test_car_area_estimate_stays_between_25_and_85_percent():
    rng = np.random.default_rng(0)
    img = rng.integers(0, 255, (120, 200, 3), dtype=np.uint8)
    total = 120 * 200
    area = detector.estimate_car_area(img)
    assert 0.25 * total <= area <= 0.85 * total


# --------------------------------------------------- the real model (optional)
@pytest.mark.skipif(not detector.MODEL_PATH.exists(), reason="weights not found in models/")
@pytest.mark.skipif(not IMAGES, reason="no images in data/samples/")
@pytest.mark.parametrize("path", IMAGES, ids=lambda p: p.name)
def test_model_output_has_the_expected_format(path):
    report, annotated = detector.detect(path)

    assert {"damages", "total_affected_area_pct", "overall_severity",
            "car_area_is_estimate", "settings"} <= set(report)
    assert 0 <= report["total_affected_area_pct"] <= 100
    assert report["overall_severity"] in LEVELS + ["none"]

    for d in report["damages"]:
        assert d["type"] in detector.CLASS_NAMES.values()
        assert 0 <= d["confidence"] <= 1
        assert d["area_pct_of_car_estimate"] >= 0
        assert 0 <= d["area_pct_of_image"] <= 100
        assert d["severity"] in LEVELS
        assert len(d["bbox"]) == 4

    original = cv2.imread(str(path))
    assert annotated.shape[:2] == original.shape[:2]