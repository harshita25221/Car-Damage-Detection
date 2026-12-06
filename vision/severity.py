"""
vision/severity.py

Rule-based severity. These are ASSUMPTIONS, not measured facts or insurer
rules. 
"""

# Parts that are normally replaced, so they count as "high" at any size.
REPLACEMENT_CLASSES = {"glass shatter", "lamp broken", "tire flat"}


AREA_THRESHOLDS = {
    "dent": (3.0, 10.0),
    "scratch": (5.0, 15.0),
    "crack": (1.0, 4.0),
}

LEVELS = ["low", "moderate", "high"]


def severity_for(name: str, area_pct: float) -> str:
    """Severity of one damage instance from its class and area."""
    if name in REPLACEMENT_CLASSES:
        return "high"
    low, high = AREA_THRESHOLDS[name]
    if area_pct < low:
        return "low"
    if area_pct < high:
        return "moderate"
    return "high"


def overall_severity(damages: list) -> str:
    """Worst severity across all detected damages, or 'none'."""
    if not damages:
        return "none"
    return max((d["severity"] for d in damages), key=LEVELS.index)