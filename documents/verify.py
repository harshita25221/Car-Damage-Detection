"""
documents/verify.py

Compares what the user TYPED (name, car model, car age) with what the uploaded
policy schedule SAYS, and checks the policy was running on the accident date
and covers damage to the user's own car.

This is a consistency check, not proof that the PDF is genuine. A forged
schedule that is internally consistent would pass. Real authentication needs
the insurer's systems.

Each check returns one of:
    match / partial / mismatch / not_found
"overall" is "ok", "review" (something differs, ask the user to look) or
"problem" (the policy looks inactive or liability-only: the claim logic should stop).
"""
from __future__ import annotations

import re
from datetime import date

from rapidfuzz import fuzz

from llm.report import own_damage_covered
from llm.rules import age_in_months

TITLES = {"mr", "mrs", "ms", "miss", "shri", "sri", "smt", "kumari", "dr"}


def _clean_name(s: str) -> str:
    words = re.sub(r"[^a-z\s]", " ", (s or "").casefold()).split()
    return " ".join(w for w in words if w not in TITLES)


def _score_to_status(score: float, match_at: float, partial_at: float) -> str:
    return "match" if score >= match_at else "partial" if score >= partial_at else "mismatch"


def _check(field: str, status: str, detail: str) -> dict:
    return {"field": field, "status": status, "detail": detail}


# ------------------------------------------------------------ single checks
def check_name(parsed_name: str | None, typed_name: str | None) -> dict:
    if not parsed_name:
        return _check("name", "not_found", "No insured name could be read from the schedule.")
    if not typed_name:
        return _check("name", "not_found", "No name was entered.")
    score = fuzz.token_set_ratio(_clean_name(parsed_name), _clean_name(typed_name))
    status = _score_to_status(score, 90, 70)
    return _check("name", status, f"Schedule says '{parsed_name}', you entered '{typed_name}' (similarity {score:.0f}).")


def check_model(make: str | None, model: str | None, typed_model: str | None) -> dict:
    parsed = " ".join(x for x in (make, model) if x).strip()
    if not parsed:
        return _check("car model", "not_found", "No make or model could be read from the schedule.")
    if not typed_model:
        return _check("car model", "not_found", "No car model was entered.")
    score = fuzz.token_set_ratio(parsed.casefold(), typed_model.casefold())
    status = _score_to_status(score, 80, 60)
    return _check("car model", status, f"Schedule says '{parsed}', you entered '{typed_model}' (similarity {score:.0f}).")


def check_age(registration_date: date | None, manufacture_year: int | None,
              typed_age_years: float | None, accident_date: date) -> dict:
    if registration_date:
        actual = age_in_months(registration_date, accident_date) / 12
        basis = f"registered {registration_date.isoformat()}"
    elif manufacture_year:
        actual = max(0.0, accident_date.year - manufacture_year)
        basis = f"manufactured in {manufacture_year}"
    else:
        return _check("car age", "not_found", "No registration date or manufacture year in the schedule.")
    if typed_age_years is None:
        return _check("car age", "not_found",
                      f"No age was entered. From the schedule the car is about {actual:.1f} years old ({basis}).")
    diff = abs(actual - typed_age_years)
    status = "match" if diff <= 1.0 else "partial" if diff <= 2.0 else "mismatch"
    return _check("car age", status,
                  f"Schedule: about {actual:.1f} years at the accident date ({basis}); you entered {typed_age_years:g}.")


def check_policy_period(start: date | None, end: date | None, accident_date: date) -> dict:
    if not start or not end:
        return _check("policy period", "not_found", "The policy start or end date could not be read.")
    if start <= accident_date <= end:
        return _check("policy period", "match",
                      f"Accident date {accident_date.isoformat()} is inside the policy period "
                      f"({start.isoformat()} to {end.isoformat()}).")
    return _check("policy period", "mismatch",
                  f"Accident date {accident_date.isoformat()} is OUTSIDE the policy period "
                  f"({start.isoformat()} to {end.isoformat()}).")


def check_cover_type(policy_type: str | None) -> dict:
    covered = own_damage_covered(policy_type or "")
    if covered is True:
        return _check("cover type", "match", f"'{policy_type}' includes damage to your own car.")
    if covered is False:
        return _check("cover type", "mismatch",
                      f"'{policy_type}' normally does not cover damage to your own car.")
    return _check("cover type", "not_found", "The policy type could not be identified.")


# ------------------------------------------------------------------- main
def verify_schedule(parsed: dict, typed: dict, accident_date: date) -> dict:
    """
    parsed : output of documents.schedule_parser.parse_schedule (after the user's corrections)
    typed  : {"name": str, "model": str, "age_years": float | None}
    """
    checks = [
        check_name(parsed.get("insured_name"), typed.get("name")),
        check_model(parsed.get("vehicle_make"), parsed.get("vehicle_model"), typed.get("model")),
        check_age(parsed.get("registration_date"), parsed.get("manufacture_year"),
                  typed.get("age_years"), accident_date),
        check_policy_period(parsed.get("policy_start"), parsed.get("policy_end"), accident_date),
        check_cover_type(parsed.get("policy_type")),
    ]
    statuses = {c["field"]: c["status"] for c in checks}
    if statuses["policy period"] == "mismatch" or statuses["cover type"] == "mismatch":
        overall = "problem"
    elif any(s in ("partial", "mismatch") for s in statuses.values()):
        overall = "review"
    else:
        overall = "ok"
    return {"checks": checks, "overall": overall}