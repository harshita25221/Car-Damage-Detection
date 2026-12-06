"""
Tests for documents/schedule_parser.py.

IMPORTANT: SAMPLE below is a schedule I INVENTED (made-up person, car and numbers),
laid out the way many Indian motor schedules look: "Label : value" lines.
Passing these tests proves the parser works on this layout; it does NOT prove it works on
every real insurer's PDF. Test it on a real (or realistic fake) schedule from each insurer.
"""
from datetime import date

import pymupdf
import pytest

from documents.schedule_parser import ScheduleError, parse_schedule, parse_text

SAMPLE = """\
Bajaj General Insurance Limited
Private Car Package Policy - Schedule cum Certificate of Insurance
UIN: IRDAN113RP0025V01200102
Policy No : OG-26-1234-5678-00000001
Insured Name : Mr. Asha Verma
Period of Insurance : From 01/03/2026 To 28/02/2027
Make / Model : MARUTI SUZUKI / SWIFT VXI
Registration No : PB 10 AB 1234
Date of Registration : 15/06/2022
Year of Manufacture : 2022
Total IDV : Rs. 5,25,000.00
Compulsory Deductible : Rs. 1,000
Voluntary Deductible : Rs. 2,500
Add-on Covers : Depreciation Shield, Consumable Expenses, Roadside Assistance
"""


def test_reads_the_main_fields():
    p = parse_text(SAMPLE)
    assert p["insurer"] == "bajaj_general"
    assert p["policy_type"] == "Private Car Package Policy"
    assert p["uin"] == "IRDAN113RP0025V01200102"
    assert p["insured_name"] == "Mr. Asha Verma"
    assert p["vehicle_make"] == "MARUTI SUZUKI" and p["vehicle_model"] == "SWIFT VXI"
    assert p["registration_number"] == "PB10AB1234"
    assert p["registration_date"] == date(2022, 6, 15)
    assert p["manufacture_year"] == 2022
    assert p["idv"] == 525000.0
    assert p["deductible"] == 3500.0                      # compulsory 1000 + voluntary 2500
    assert (p["policy_start"], p["policy_end"]) == (date(2026, 3, 1), date(2027, 2, 28))
    assert {"Depreciation Shield", "Consumable Expenses", "Roadside Assistance"} <= set(p["addons"])
    assert p["missing"] == []


def test_value_on_the_next_line_is_found():
    text = SAMPLE.replace("Insured Name : Mr. Asha Verma", "Insured Name\nMr. Asha Verma")
    assert parse_text(text)["insured_name"] == "Mr. Asha Verma"


def test_month_names_and_dashes_in_dates():
    text = SAMPLE.replace("From 01/03/2026 To 28/02/2027", "From 01-Mar-2026 To 28 Feb 2027")
    p = parse_text(text)
    assert (p["policy_start"], p["policy_end"]) == (date(2026, 3, 1), date(2027, 2, 28))


def test_liability_only_policy_is_recognised():
    text = SAMPLE.replace("Private Car Package Policy", "Liability Only Policy for Private Car")
    assert parse_text(text)["policy_type"] == "Liability Only"


def test_missing_fields_are_reported_not_invented():
    p = parse_text("Some random insurer\nPolicy No : ABC1234567\n" + "x " * 100)
    assert p["idv"] is None and p["insured_name"] is None
    assert "idv" in p["missing"] and "insured_name" in p["missing"]


def test_reads_a_real_pdf_and_rejects_an_empty_one(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    y = 60
    for line in SAMPLE.splitlines():
        page.insert_text((40, y), line, fontsize=10)
        y += 16
    path = tmp_path / "schedule.pdf"
    doc.save(path)
    assert parse_schedule(path)["idv"] == 525000.0
    assert parse_schedule(path.read_bytes())["insured_name"] == "Mr. Asha Verma"   # bytes, as from the app

    empty = pymupdf.open()
    empty.new_page()
    empty_path = tmp_path / "empty.pdf"
    empty.save(empty_path)
    with pytest.raises(ScheduleError):
        parse_schedule(empty_path)