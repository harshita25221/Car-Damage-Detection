"""
llm/report.py

Puts everything together:
    damage JSON + schedule + workshop estimate items + retrieved policy chunks
        -> calculation (llm/rules.py) -> prompt (llm/prompts.py) -> final report.

Works WITHOUT an LLM too (use_llm=False): you get a plain template report built
from the same calculation. That is also the automatic fallback if the LLM call fails.

Uses Groq as the high-speed LLM provider (requires GROQ_API_KEY in .env).
"""
from __future__ import annotations

import os
import re
import traceback
from dotenv import load_dotenv

from llm import prompts, rules

DEFAULT_MODEL = "openai/gpt-oss-120b"
DISCLAIMER = ("This is an AI-assisted estimate based on a photo and the policy text. "
              "The insurer's surveyor makes the final assessment.")

OWN_DAMAGE_WORDS = ("comprehensive", "package", "own damage", "own-damage", "bundled")


def get_secret(key: str, default: str = "") -> str:
    """Read configuration from environment (.env) first, then Streamlit secrets."""
    load_dotenv()
    val = (os.getenv(key) or "").strip()
    if val:
        return val
    try:
        import streamlit as st
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default


def call_llm(system: str, user: str) -> str:
    """Call Groq API using high-performance open models."""
    api_key = get_secret("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured in .env or Streamlit secrets")

    from groq import Groq
    client = Groq(api_key=api_key)
    model = get_secret("GROQ_MODEL") or get_secret("LLM_MODEL") or DEFAULT_MODEL

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        max_tokens=1200,
        temperature=0.2
    )
    if resp.choices and resp.choices[0].message:
        return resp.choices[0].message.content or ""
    return ""


def own_damage_covered(policy_type: str) -> bool | None:
    """True/False when the policy type makes it clear, None when unknown."""
    t = (policy_type or "").lower()
    if any(w in t for w in OWN_DAMAGE_WORDS):
        return True
    if "liability" in t or "third" in t:
        return False
    return None


# ------------------------------------------------------------- safety check
_AMOUNT_RE = re.compile(r"(?:Rs\.?|₹)\s?([\d,]+(?:\.\d+)?)")


def _amounts(text: str) -> set[float]:
    if not text or not isinstance(text, str):
        return set()
    out = set()
    for m in _AMOUNT_RE.findall(text):
        try:
            out.add(round(float(m.replace(",", "")), 2))
        except ValueError:
            pass
    return out


def unexplained_amounts(report_text: str, calc: dict, chunks: list[dict]) -> list[float]:
    """Rupee amounts in the LLM text that appear neither in the calculation nor in the sources."""
    if not report_text or not isinstance(report_text, str):
        return []
    allowed = _amounts(prompts.format_calculation(calc)) | _amounts(prompts.format_sources(chunks, 10**6))
    for k in ("deductible", "payable", "gross_assessed", "net_assessed"):
        v = calc.get(k)
        if isinstance(v, (int, float)):
            allowed.add(round(float(v), 2))
    return sorted(a for a in _amounts(report_text) if a not in allowed)


# ---------------------------------------------------------- template report
def template_report(damage_report: dict, schedule: dict, calc: dict, chunks: list[dict]) -> str:
    lines = ["1. Damage detected"]
    for d in damage_report.get("damages", []):
        lines.append(f'   - {d["type"]} (confidence {d["confidence"]:.2f}, about '
                     f'{d["area_pct_of_car_estimate"]}% of the estimated car area, severity: {d["severity"]})')
    if not damage_report.get("damages"):
        lines.append("   - No damage detected above the confidence threshold.")
    lines += ["", "2. Policy status",
              f'   Insurer: {schedule.get("insurer_display", schedule.get("insurer", "unknown"))}; '
              f'policy type: {schedule.get("policy_type", "unknown")}; '
              f'add-ons: {", ".join(schedule.get("addons", []) or []) or "none listed"}.',
              "", "3. Estimated settlement", prompts.format_calculation(calc), "",
              "4. Policy text found (read before relying on the estimate)"]
    for i, c in enumerate(chunks[:5], 1):
        m = c.get("metadata") or {}
        lines.append(f'   [S{i}] {m.get("doc_type")} p.{m.get("page_start")} - {m.get("cover") or m.get("section")}')
    lines += ["", "5. What to check and next steps",
              "   - Inform the insurer about the loss as soon as possible and keep the vehicle safe.",
              "   - Confirm the deductible, add-ons and depreciation rules in your policy documents.",
              "", "6. Note", f"   {DISCLAIMER}"]
    return "\n".join(lines)


# ------------------------------------------------------------------ main API
def build_claim_report(damage_report: dict, schedule: dict, claim_items: list[dict],
                       chunks: list[dict], use_llm: bool = True) -> dict:
    """
    Returns {"text", "calculation", "sources", "warnings", "used_llm"}.
    schedule must contain vehicle_age_months and deductible (see llm/rules.py).
    """
    warnings: list[str] = []
    sources = [{"label": f"S{i}", "id": c.get("id"), **{k: (c.get("metadata") or {}).get(k) for k in
               ("insurer", "doc_type", "page_start", "section", "cover")}}
               for i, c in enumerate(chunks, 1)]

    if own_damage_covered(schedule.get("policy_type", "")) is False:
        text = ("Your policy appears to be a liability-only (third-party) policy. Damage to your own car "
                "is normally not covered by such a policy, so no own-damage settlement is calculated. "
                "Please check your policy documents or ask your insurer.\n\n" + DISCLAIMER)
        return {"text": text, "calculation": None, "sources": sources, "warnings": warnings, "used_llm": False}

    calc = rules.compute_claim(claim_items, schedule["vehicle_age_months"], schedule["deductible"],
                               schedule.get("idv"), schedule.get("addons"))

    text, used = None, False
    if use_llm:
        try:
            user_prompt = prompts.build_user_prompt(damage_report, schedule, calc, chunks)
            text = call_llm(prompts.SYSTEM_PROMPT, user_prompt)
            if text and text.strip():
                used = True
                extra = unexplained_amounts(text, calc, chunks)
                if extra:
                    warnings.append(f"The generated text mentions amounts not found in the calculation or "
                                    f"sources: {extra}. Please verify them.")
            else:
                text = None
        except Exception as e:
            traceback.print_exc()
            warnings.append(f"LLM unavailable ({type(e).__name__}); showing the template report.")
    if text is None:
        text = template_report(damage_report, schedule, calc, chunks)

    return {"text": text, "calculation": calc, "sources": sources, "warnings": warnings, "used_llm": used}
