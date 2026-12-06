"""
config/settings.py

Paths and numbers you may want to change, in ONE place.
"""
from pathlib import Path

# --- vision model -------------------------------------------------------
MODEL_PATH = Path("models/best_cardd_yolo26m_960_seg.pt")
IMGSZ = 960   # the model was trained at 960, so predict at 960
CONF = 0.25   # starting threshold; tune it from the validation F1 curve

# --- severity rules (ASSUMPTIONS, tune and justify in your report) -------
# (low -> moderate, moderate -> high), as % of the estimated car area
AREA_THRESHOLDS = {
    "dent": (3.0, 10.0),
    "scratch": (5.0, 15.0),
    "crack": (1.0, 4.0),
}

# --- folders ------------------------------------------------------------
POLICIES_DIR = Path("data/policies")
VECTORSTORE_DIR = Path("vectorstore")
OUTPUTS_DIR = Path("outputs")