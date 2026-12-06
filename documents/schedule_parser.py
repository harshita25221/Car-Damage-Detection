"""
documents/schedule_parser.py

Reads the policy SCHEDULE (certificate of insurance) the user uploads and returns
the facts the rest of the pipeline needs: insurer, policy type, IDV, deductible,
add-ons, vehicle, registration date, policy period.

How it works: PDF text -> look for labels such as "Insured Name", "IDV",
"Date of Registration" -> take the value next to the label.

IMPORTANT LIMITS
  * It is label based and was tested only on schedule text I wrote myself, because
    I have not seen a real schedule. Real layouts differ. That is why the app shows
    the extracted values and lets the user correct them, and why `missing` lists
    what was not found.
  * Scanned (image-only) PDFs have no text; they raise ScheduleError.
  * Everything runs locally. Nothing is sent to an LLM. The schedule contains
    personal data (name, policy number, registration number); do not store or log it.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path

import pymupdf

from rag.retrieve import INSURER_DISPLAY, normalize_insurer


class ScheduleError(Exception):
    """The PDF could not be read as a policy schedule."""


# regex -> add-on name shown to the user (matched against the lower-case text)
ADDON_PATTERNS = {
    r"depreciation shield": "Depreciation Shield",
    r"zero[\s-]*dep(?:reciation)?|nil[\s-]*dep(?:reciation)?|depreciation (?:cover|waiver|reimbursement|protect)":
        "Zero / Nil Depreciation",
    r"consumables?": "Consumable Expenses",
    r"engine (?:protect|protector|secure|safeguard|guard)": "Engine Protector",
    r"return to invoice|invoice cover": "Return to Invoice",
    r"tyre (?:secure|safeguard|protect|protector|cover)|tire (?:secure|protect)": "Tyre Protect",
    r"no[\s-]*claim[\s-]*bonus protect|ncb protect": "No Claim Bonus Protection",
    r"road ?side assistance|rsa\b": "Roadside Assistance",
    r"key (?:replacement|and lock)|keys and locks": "Key Replacement",
    r"rim safeguard": "Rim Safeguard",
    r"daily allowance|conveyance benefit": "Daily Allowance / Conveyance",
}

# (id, text that must appear) - first match wins, most specific first
POLICY_TYPES = [
    (r"liability only|act only|third[\s-]*party only", "Liability Only"),
    (r"stand[\s-]*alone own[\s-]*damage|standalone od", "Standalone Own Damage"),
    (r"package policy|comprehensive", "Private Car Package Policy"),
    (r"bundled", "Private Car Bundled Policy"),
]

_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_DATE_RE = re.compile(
    r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})\b"            # 31/12/2026, 31-12-2026
    r"|\b(\d{1,2})[\s\-]+([A-Za-z]{3,9})[\s\-,]+(\d{4})\b")  # 31 Dec 2026, 31-Dec-2026
_PLATE_RE = re.compile(r"\b([A-Z]{2})[\s-]?(\d{1,2})[\s-]?([A-Z]{1,3})[\s-]?(\d{4})\b")
_AMOUNT_RE = re.compile(r"(\d[\d,]*(?:\.\d+)?)")
_LABEL_TRIM = " :-–|\t"


# ---------------------------------------------------------------- reading
def extract_text(source) -> str:
    """source: path (str/Path) or the bytes of the uploaded PDF."""
    try:
        doc = pymupdf.open(stream=source, filetype="pdf") if isinstance(source, (bytes, bytearray)) \
            else pymupdf.open(Path(source))
    except Exception as e:
        raise ScheduleError(f"Could not open the PDF ({e}).") from e
    text = "\n".join(page.get_text("text") for page in doc)
    text = unicodedata.normalize("NFKC", text)
    if len(text.strip()) < 80:
        raise ScheduleError("This PDF has no readable text (it may be a scanned image). "
                            "Please upload the original PDF from your insurer, or enter the details by hand.")
    return text


# ---------------------------------------------------------------- helpers
def _find_dates(s: str) -> list[date]:
    out = []
    for m in _DATE_RE.finditer(s):
        try:
            if m.group(1):
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            else:
                d, y = int(m.group(4)), int(m.group(6))
                mo = _MONTHS.get(m.group(5)[:3].lower())
                if not mo:
                    continue
            out.append(date(y, mo, d))
        except ValueError:
            continue
    return out


def _amount(s: str | None) -> float | None:
    if not s:
        return None
    m = _AMOUNT_RE.search(s.replace("₹", " ").replace("Rs.", " ").replace("Rs", " "))
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return None


def _value(lines: list[str], label_pattern: str, lookahead: int = 1) -> str | None:
    """Text after the label on the same line, or the next non-empty line."""
    rx = re.compile(label_pattern, re.I)
    for i, line in enumerate(lines):
        m = rx.search(line)
        if not m:
            continue
        rest = line[m.end():].strip(_LABEL_TRIM)
        if rest:
            return rest
        for nxt in lines[i + 1:i + 1 + lookahead]:
            if nxt.strip():
                return nxt.strip(_LABEL_TRIM)
    return None


def _window(lines: list[str], label_pattern: str, size: int = 3) -> str:
    rx = re.compile(label_pattern, re.I)
    for i, line in enumerate(lines):
        if rx.search(line):
            return " ".join(lines[i:i + size])
    return ""


# ------------------------------------------------------------------ main
def parse_text(text: str) -> dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    low = text.lower()
    out: dict = {}

    # insurer: look in the header part of the document
    out["insurer"] = normalize_insurer(text[:3000]) or normalize_insurer(text)
    out["insurer_display"] = INSURER_DISPLAY.get(out["insurer"])

    uins = re.findall(r"IRDAN\w+", text)
    out["uin"] = next((u for u in uins if "/A" not in u), None)

    out["policy_type"] = next((name for pat, name in POLICY_TYPES if re.search(pat, low)), None)

    num = _value(lines, r"policy\s*(?:no\.?|number)\b")
    m = re.search(r"[A-Z0-9][A-Z0-9/\-]{5,}", num or "")
    out["policy_number"] = m.group(0) if m else None

    out["insured_name"] = _value(
        lines, r"(?:name of (?:the )?insured|insured(?:'s)? name|policy ?holder(?:'s)? name|customer name)\b")

    # vehicle
    combo = _value(lines, r"make\s*(?:/|&|and)\s*model\b")
    if combo:
        parts = [p.strip() for p in re.split(r"\s*/\s*|\s{2,}", combo, maxsplit=1)]
        out["vehicle_make"], out["vehicle_model"] = parts[0], (parts[1] if len(parts) > 1 else "")
    else:
        out["vehicle_make"] = _value(lines, r"^\s*(?:vehicle\s+)?make\b")
        out["vehicle_model"] = _value(lines, r"^\s*(?:vehicle\s+)?(?:model|variant)\b")
    plate = _PLATE_RE.search(text.upper())
    out["registration_number"] = "".join(plate.groups()) if plate else None

    reg = _value(lines, r"(?:date of registration|registration date|reg\.?\s*date|date of reg\.?)\b", 1)
    dates = _find_dates(reg or "")
    out["registration_date"] = dates[0] if dates else None
    yr = re.search(r"\b(19[89]\d|20[0-4]\d)\b",
                   _value(lines, r"(?:year of manufacture|manufacturing year|mfg\.?\s*year|year of mfg)\b") or "")
    out["manufacture_year"] = int(yr.group(1)) if yr else None

    # money
    out["idv"] = next((a for pat in (r"total\s*idv\b", r"insured declared value", r"\bidv\b")
                       if (a := _amount(_value(lines, pat))) is not None), None)
    comp = _amount(_value(lines, r"compulsory\s+(?:deductible|excess)"))
    vol = _amount(_value(lines, r"voluntary\s+(?:deductible|excess)"))
    generic = _amount(_value(lines, r"\b(?:deductible|excess)\b")) if comp is None and vol is None else None
    out["deductible"] = (comp or 0) + (vol or 0) if (comp is not None or vol is not None) else generic

    # policy period
    window = _window(lines, r"(?:policy period|period of insurance)\b", 3)
    pd = _find_dates(window)
    if len(pd) < 2:
        start = _find_dates(_window(lines, r"(?:valid from|from date|start date|policy start)\b", 2))
        end = _find_dates(_window(lines, r"(?:valid (?:till|upto|up to|to)|to date|end date|expiry date|policy end)\b", 2))
        pd = (start[:1] + end[:1]) if start and end else pd
    out["policy_start"], out["policy_end"] = (pd[0], pd[1]) if len(pd) >= 2 else (None, None)

    out["addons"] = sorted({name for pat, name in ADDON_PATTERNS.items() if re.search(pat, low)})

    key_fields = ["insurer", "policy_type", "insured_name", "vehicle_model", "idv", "deductible",
                  "policy_start", "policy_end"]
    out["missing"] = [k for k in key_fields if not out.get(k)]
    if not out.get("registration_date") and not out.get("manufacture_year"):
        out["missing"].append("registration_date")
    return out


def parse_schedule(source) -> dict:
    """source: path or bytes of the uploaded PDF."""
    return parse_text(extract_text(source))