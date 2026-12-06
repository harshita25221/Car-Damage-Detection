"""
llm/rules.py

All the claim ARITHMETIC lives here, in plain Python, never in the LLM.
The LLM only explains these numbers; it must not recalculate them.

Where the numbers come from
---------------------------
The depreciation rules below are identical in the "Private Car Package Policy"
wordings of Bajaj General (p.1), Tata AIG Auto Secure (p.2), Shriram General
(p.2) and ICICI Lombard (p.1), i.e. they are the standard Indian private-car
rules. The sequence "gross - depreciation - deductible = payable" follows the
sample claim calculation in the Tata AIG Customer Information Sheet (p.8).

What this module does NOT do (insurer-specific, left to the retrieved text):
  * add-on conditions (e.g. Bajaj Depreciation Shield: authorised workshop,
    usable at most twice per policy period) - reported in `notes`
  * IDV / total-loss settlement, no-claim bonus, taxes, salvage

Schedule dict expected from documents/schedule_parser.py (keys you rely on here):
  insurer, policy_type, idv, deductible, addons (list of names), vehicle_age_months
Claim items (one dict per line of the workshop estimate):
  {"description": str, "kind": "part" | "labour" | "paint", "amount": float,
   "material": str (parts only), "consolidated": bool (paint only, default True),
   "material_cost": float (paint only, when the bill separates it)}
"""
from __future__ import annotations

from datetime import date

# ------------------------------------------------------------------ rates
# Parts replaced: rate depends on the MATERIAL of the part.
MATERIAL_RATES = {
    "plastic": 0.50, "rubber": 0.50, "nylon": 0.50,
    "tyre": 0.50, "battery": 0.50, "airbag": 0.50,
    "fibre": 0.30,
    "glass": 0.0,
}
# Every other part (metal, wood, ...): rate depends on the VEHICLE AGE.
AGE_BASED_MATERIALS = {"metal", "wood", "other"}

# (upper limit in months, rate). "Not exceeding 6 months" -> nil, etc.
AGE_BANDS = [(6, 0.0), (12, 0.05), (24, 0.10), (36, 0.15),
             (48, 0.25), (60, 0.35), (120, 0.40)]
OVER_10_YEARS_RATE = 0.50

PAINT_RATE = 0.50                   # applied to the paint MATERIAL cost only
PAINT_CONSOLIDATED_SHARE = 0.25     # consolidated bill: material = 25% of charges
CTL_THRESHOLD = 0.75                # repair cost > 75% of IDV -> constructive total loss

# Add-ons whose name contains this word waive depreciation on replaced parts...
DEPRECIATION_ADDON_WORD = "depreciation"
# ...except for these materials (Bajaj "Depreciation Shield" excludes tyres and battery).
ADDON_EXCLUDED_MATERIALS = {"tyre", "battery"}

# ASSUMPTION: typical material of common parts, for the app's part dropdown.
# The wording classifies by material, so confirm against the workshop estimate.
PART_MATERIAL = {
    "front bumper": "plastic", "rear bumper": "plastic", "grille": "plastic",
    "side mirror": "plastic", "headlamp": "plastic", "tail lamp": "plastic",
    "bonnet": "metal", "front door": "metal", "rear door": "metal",
    "fender": "metal", "roof": "metal", "boot lid": "metal", "alloy wheel": "metal",
    "windshield": "glass", "rear windshield": "glass", "side window": "glass",
    "tyre": "tyre",
}


# ---------------------------------------------------------------- helpers
def age_in_months(registration: date, loss_date: date) -> float:
    """Vehicle age at the date of loss, in months (approximate: days / 30.44)."""
    return max(0.0, (loss_date - registration).days / 30.4375)


def age_rate(age_months: float) -> float:
    for limit, rate in AGE_BANDS:
        if age_months <= limit:
            return rate
    return OVER_10_YEARS_RATE


def material_rate(material: str, age_months: float) -> float:
    m = material.lower().strip()
    if m in MATERIAL_RATES:
        return MATERIAL_RATES[m]
    if m in AGE_BASED_MATERIALS:
        return age_rate(age_months)
    allowed = sorted(set(MATERIAL_RATES) | AGE_BASED_MATERIALS)
    raise ValueError(f"Unknown material '{material}'. Use one of: {allowed}")


def _r(x: float) -> float:
    return round(x + 1e-9, 2)


# ------------------------------------------------------------- main API
def compute_claim(items: list[dict], age_months: float, deductible: float,
                  idv: float | None = None, addons: list[str] | None = None) -> dict:
    """Return the full calculation as a dict (safe to pass to the LLM and the UI)."""
    addons = addons or []
    waived = any(DEPRECIATION_ADDON_WORD in a.lower() for a in addons)
    notes: list[str] = []

    # Tyre rule: tyre damage is payable only if the vehicle is damaged at the same
    # time (then limited to 50% of replacement cost = the 50% depreciation below).
    other_damage = any(
        (i["kind"] == "part" and i.get("material", "").lower() != "tyre") or i["kind"] == "paint"
        for i in items
    )

    lines, gross, dep_total = [], 0.0, 0.0
    for it in items:
        kind, amount = it["kind"], float(it["amount"])
        line = {"description": it.get("description", ""), "kind": kind,
                "material": it.get("material", ""), "amount": _r(amount),
                "dep_rate": 0.0, "dep_amount": 0.0, "admissible": True, "note": ""}

        if kind == "part":
            mat = it["material"].lower().strip()
            if mat == "tyre" and not other_damage:
                line.update(admissible=False,
                            note="Tyre damage alone is not payable (wording: payable only if the "
                                 "vehicle is damaged at the same time, limited to 50% of replacement cost).")
                notes.append("Tyre-only damage is excluded by the wording.")
            else:
                rate = material_rate(mat, age_months)
                if waived and mat not in ADDON_EXCLUDED_MATERIALS:
                    line["note"] = "Depreciation waived by the depreciation add-on."
                    rate = 0.0
                elif waived:
                    line["note"] = "Add-on does not cover this material; normal depreciation applies."
                if mat == "tyre":
                    line["note"] = (line["note"] + " Tyre liability is limited to 50% of replacement cost.").strip()
                line["dep_rate"] = rate
                line["dep_amount"] = _r(amount * rate)

        elif kind == "paint":
            if it.get("consolidated", True) or "material_cost" not in it:
                base = amount * PAINT_CONSOLIDATED_SHARE
                line["note"] = "Consolidated bill: material taken as 25% of painting charges."
            else:
                base = float(it["material_cost"])
            rate = 0.0 if waived else PAINT_RATE
            line["dep_rate"] = rate
            line["dep_amount"] = _r(base * rate)
            if waived:
                line["note"] = (line["note"] + " Depreciation waived by the depreciation add-on.").strip()

        elif kind != "labour":
            raise ValueError(f"Unknown item kind '{kind}' (use part, labour or paint).")

        if line["admissible"]:
            gross += amount
            dep_total += line["dep_amount"]
        lines.append(line)

    gross, dep_total = _r(gross), _r(dep_total)
    net_assessed = _r(gross - dep_total)
    deductible = _r(float(deductible))
    payable = _r(max(0.0, net_assessed - deductible))

    if waived:
        notes.append("A depreciation add-on is on the policy. Check its conditions in the add-on wording "
                     "(for example authorised-workshop requirement and how many times it can be used).")
    if idv and gross > CTL_THRESHOLD * float(idv):
        notes.append(f"Repair cost is above 75% of IDV (Rs {float(idv):,.0f}); the vehicle may be treated "
                     f"as a constructive total loss, which is settled differently.")
    if net_assessed < deductible:
        notes.append("The deductible is larger than the assessed amount, so nothing is payable.")

    return {
        "lines": lines,
        "gross_assessed": gross,
        "depreciation_total": dep_total,
        "net_assessed": net_assessed,
        "deductible": deductible,
        "payable": payable,
        "age_months": round(age_months, 1),
        "depreciation_addon_applied": waived,
        "notes": notes,
    }
