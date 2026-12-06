"""
llm/prompts.py

Prompt text for the claim-assistance report. Kept in one file so you can
change wording without touching any logic.

The LLM is a WRITER, not a calculator: every number it may use is given in
the CALCULATION block, and every policy statement must come from a SOURCE.
"""
from __future__ import annotations

import json

SYSTEM_PROMPT = """You are a motor-insurance claim assistant for private cars in India.
You explain an AI damage assessment and a pre-computed claim calculation to the car owner.

Rules you must follow:
1. Use ONLY the information in the user message: DAMAGE REPORT, POLICY SCHEDULE FACTS,
   CALCULATION and POLICY SOURCES. Never use outside knowledge about this insurer.
2. NEVER calculate or change any amount. Copy amounts exactly from CALCULATION.
3. Every statement about what the policy covers, excludes or requires must cite its
   source like [S2]. If the sources do not contain the answer, write
   "not found in the retrieved policy text" instead of guessing.
4. The damage report comes from an automatic model. Say that damage type and area are
   estimates, that the damaged part was chosen by the user, and that the final decision is
   made by the insurer's surveyor.
5. Do not promise that the claim will be approved. Do not give legal advice.
6. Plain text, no markdown tables, at most 350 words, in the sections requested."""

USER_TEMPLATE = """DAMAGE REPORT (from the vision model)
{damage_json}

POLICY SCHEDULE FACTS
{schedule_json}

CALCULATION (computed by code; copy these amounts, do not recompute)
{calculation}

POLICY SOURCES
{sources}

Write the report with exactly these sections:
1. Damage detected
2. Policy status
3. Estimated settlement
4. What your policy says (with [S#] citations)
5. What to check and next steps
6. Note (one sentence: AI-assisted estimate, to be verified by the insurer's surveyor)"""

# Fields of the schedule the LLM is allowed to see (no name, policy number or registration).
SCHEDULE_FIELDS = ["insurer_display", "policy_type", "idv", "deductible", "addons",
                   "vehicle_make", "vehicle_model", "vehicle_age_months", "policy_start", "policy_end"]


def public_schedule(schedule: dict) -> dict:
    out = {}
    for k in SCHEDULE_FIELDS:
        if k in schedule:
            v = schedule[k]
            if hasattr(v, "isoformat"):
                v = v.isoformat()
            out[k] = v
    return out


def format_sources(chunks: list[dict], max_chars: int = 1300) -> str:
    out = []
    for i, c in enumerate(chunks, 1):
        m = c.get("metadata") or {}
        where = m.get("cover") or m.get("section") or ""
        head = f'[S{i}] {m.get("insurer_display", m.get("insurer", ""))} | {m.get("doc_type", "")} | p.{m.get("page_start", "?")}'
        if where:
            head += f" | {where}"
        body = (c.get("text") or "").split("\n", 1)[-1]          # drop the [..] header line
        out.append(f"{head}\n{body[:max_chars]}")
    return "\n\n".join(out) if out else "(no policy text retrieved)"


def format_calculation(calc: dict) -> str:
    rows = [f'- {l.get("description") or l.get("kind", "item")} ({l.get("kind", "")}{", " + l.get("material", "") if l.get("material") else ""}): '
            f'amount Rs {float(l.get("amount", 0.0)):,.2f}, depreciation {float(l.get("dep_rate", 0.0))*100:.0f}% = Rs {float(l.get("dep_amount", 0.0)):,.2f}'
            + ("" if l.get("admissible", True) else " [NOT PAYABLE]") + (f' ({l["note"]})' if l.get("note") else "")
            for l in calc.get("lines", [])]
    rows += [
        f'Gross assessed amount: Rs {float(calc.get("gross_assessed", 0.0)):,.2f}',
        f'Less depreciation: Rs {float(calc.get("depreciation_total", 0.0)):,.2f}',
        f'Net assessed amount: Rs {float(calc.get("net_assessed", 0.0)):,.2f}',
        f'Less deductible (from schedule): Rs {float(calc.get("deductible", 0.0)):,.2f}',
        f'ESTIMATED PAYABLE: Rs {float(calc.get("payable", 0.0)):,.2f}',
        f'Vehicle age used: {calc.get("age_months", 0.0)} months',
    ]
    rows += [f"Note: {n}" for n in calc.get("notes", [])]
    return "\n".join(rows)


def build_user_prompt(damage_report: dict, schedule: dict, calc: dict, chunks: list[dict]) -> str:
    damage = {k: damage_report[k] for k in
              ("damages", "total_affected_area_pct", "overall_severity", "car_area_is_estimate", "part")
              if k in damage_report}
    return USER_TEMPLATE.format(
        damage_json=json.dumps(damage, indent=1, ensure_ascii=False, default=str),
        schedule_json=json.dumps(public_schedule(schedule), indent=1, ensure_ascii=False, default=str),
        calculation=format_calculation(calc),
        sources=format_sources(chunks),
    )
