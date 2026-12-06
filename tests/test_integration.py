"""
tests/test_integration.py

Comprehensive end-to-end integration test verifying the complete 10-step pipeline:
1. Image loading & YOLO26m inference
2. Damage severity assessment & visualization
3. Policy schedule parsing (PyMuPDF)
4. Policy consistency verification
5. RAG query building & ChromaDB clause retrieval
6. Deterministic claim arithmetic & depreciation rules
7. Final claim report generation with policy references
"""

from datetime import date
from pathlib import Path
import pytest
import cv2

from vision.detector import detect, MODEL_PATH
from vision.severity import overall_severity
from documents.schedule_parser import parse_text
from documents.verify import verify_schedule
from rag.retrieve import retrieve, build_queries
from rag.ingest import get_collection
from llm.rules import compute_claim
from llm.report import build_claim_report


SAMPLE_SCHEDULE = """\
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


def test_complete_end_to_end_pipeline():
    # Step 1 & 2: Vehicle Image & YOLO Detection
    sample_img = Path("data/samples/000012.jpg")
    assert sample_img.exists(), "Sample image 000012.jpg must exist"
    assert MODEL_PATH.exists(), "Model checkpoint must exist"

    damage_report, annotated_img = detect(str(sample_img))
    assert "damages" in damage_report
    assert "overall_severity" in damage_report
    assert annotated_img.shape[:2] == cv2.imread(str(sample_img)).shape[:2]

    # Step 3: Policy Schedule Parsing
    parsed_schedule = parse_text(SAMPLE_SCHEDULE)
    assert parsed_schedule["insurer"] == "bajaj_general"
    assert parsed_schedule["idv"] == 525000.0
    assert parsed_schedule["deductible"] == 3500.0
    assert "Depreciation Shield" in parsed_schedule["addons"]

    # Step 4: Verification Checks
    typed_info = {
        "name": "Asha Verma",
        "model": "Swift Vxi",
        "age_years": 4.0
    }
    accident_date = date(2026, 6, 15)
    verification = verify_schedule(parsed_schedule, typed_info, accident_date)
    assert verification["overall"] in ("ok", "review")

    # Step 5: RAG Clause Retrieval from ChromaDB
    collection = get_collection()
    assert collection.count() > 0, "ChromaDB policy collection must contain chunks"
    
    queries = build_queries(damage_report, parsed_schedule)
    retrieved_chunks = retrieve(queries, parsed_schedule["insurer"], max_chunks=3)
    assert len(retrieved_chunks) > 0, "RAG should return relevant chunks"
    assert retrieved_chunks[0]["metadata"]["insurer"] == "bajaj_general"

    # Step 6: Workshop Estimate & Deterministic Calculation
    workshop_items = [
        {"description": "Tire replacement", "kind": "part", "material": "tyre", "amount": 6000.0},
        {"description": "Bumper repair & paint", "kind": "paint", "material": "", "amount": 4000.0, "consolidated": True},
        {"description": "Fitting labour", "kind": "labour", "material": "", "amount": 1000.0}
    ]
    calc = compute_claim(
        items=workshop_items,
        age_months=48.0,
        deductible=parsed_schedule["deductible"],
        idv=parsed_schedule["idv"],
        addons=parsed_schedule["addons"]
    )
    assert calc["gross_assessed"] == 11000.0
    assert calc["deductible"] == 3500.0
    assert calc["payable"] >= 0.0

    # Step 7: Claim Report Generation
    schedule_for_report = dict(parsed_schedule)
    schedule_for_report["vehicle_age_months"] = 48.0
    report = build_claim_report(
        damage_report=damage_report,
        schedule=schedule_for_report,
        claim_items=workshop_items,
        chunks=retrieved_chunks,
        use_llm=True
    )
    assert "text" in report
    assert len(report["text"]) > 100
    assert report["calculation"] is not None
    assert "payable" in report["calculation"]
