"""
config/classes.py

Everything about the damage classes in ONE place. If you later retrain with
more classes (for example after merging VehiDE), this is the file you edit.
The class ids must match the order used in training (cardd_rfs.yaml).
"""

CLASS_NAMES = {
    0: "dent",
    1: "scratch",
    2: "crack",
    3: "glass shatter",
    4: "lamp broken",
    5: "tire flat",
}

# BGR colours used when drawing masks (same as the Colab utils.py)
CLASS_COLORS = {
    0: (255, 100, 50),
    1: (0, 0, 255),
    2: (0, 165, 255),
    3: (255, 255, 0),
    4: (255, 0, 255),
    5: (0, 255, 255),
}

# Parts that are normally replaced rather than repaired (assumption)
REPLACEMENT_CLASSES = {"glass shatter", "lamp broken", "tire flat"}