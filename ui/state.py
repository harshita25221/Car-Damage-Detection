"""
ui/state.py

Centralized Streamlit session_state initialization, getters/setters,
and dependency-aware invalidation helpers.
"""

from datetime import date
from typing import Any, Dict, List, Optional
import streamlit as st


STEPS_METADATA = [
    {"num": 1, "id": "p1_vehicle_input", "title": "Vehicle Image", "sub": "Upload / Camera / Samples", "icon": "🚗"},
    {"num": 2, "id": "p2_damage_detection", "title": "Damage Detection", "sub": "YOLO26m Execution", "icon": "⚡"},
    {"num": 3, "id": "p3_detection_results", "title": "Detection Results", "sub": "Masks, Bboxes & Severity", "icon": "📊"},
    {"num": 4, "id": "p4_policy_upload", "title": "Policy Upload", "sub": "PDF Schedule Extraction", "icon": "📄"},
    {"num": 5, "id": "p5_policy_verification", "title": "Policy Verification", "sub": "Consistency Validation", "icon": "🛡️"},
    {"num": 6, "id": "p6_workshop_estimates", "title": "Workshop Estimates", "sub": "Repair Items & Costs", "icon": "🔧"},
    {"num": 7, "id": "p7_policy_retrieval", "title": "Policy Retrieval (RAG)", "sub": "Insurer Clauses", "icon": "🔍"},
    {"num": 8, "id": "p8_claim_estimation", "title": "Claim Estimation", "sub": "Settlement Math", "icon": "💰"},
    {"num": 9, "id": "p9_ai_explanation", "title": "AI Explanation", "sub": "Citations & Guidance", "icon": "🤖"},
    {"num": 10, "id": "p10_export_report", "title": "Export Report", "sub": "Markdown Preview & Download", "icon": "📥"},
]


def init_session_state():
    """Ensure all required keys exist in session_state."""
    if "current_step" not in st.session_state:
        st.session_state.current_step = 1

    if "step_completed" not in st.session_state:
        st.session_state.step_completed = {i: False for i in range(1, 11)}

    # Page 1: Vehicle Image Input
    if "selected_image_source" not in st.session_state:
        st.session_state.selected_image_source = None
    if "selected_image_path" not in st.session_state:
        st.session_state.selected_image_path = None
    if "image_bytes" not in st.session_state:
        st.session_state.image_bytes = None
    if "image_meta" not in st.session_state:
        st.session_state.image_meta = {}
    if "original_image_rgb" not in st.session_state:
        st.session_state.original_image_rgb = None

    # Page 2 & 3: Damage Detection & Results
    if "damage_report" not in st.session_state:
        st.session_state.damage_report = None
    if "annotated_image_rgb" not in st.session_state:
        st.session_state.annotated_image_rgb = None
    if "is_detecting" not in st.session_state:
        st.session_state.is_detecting = False

    # Page 4: Policy Schedule
    if "policy_pdf_bytes" not in st.session_state:
        st.session_state.policy_pdf_bytes = None
    if "parsed_schedule" not in st.session_state:
        st.session_state.parsed_schedule = None
    if "policy_source_label" not in st.session_state:
        st.session_state.policy_source_label = "None"

    # Page 5: Policy Verification
    if "user_verification_input" not in st.session_state:
        st.session_state.user_verification_input = {
            "name": "Asha Verma",
            "model": "Maruti Suzuki Swift Vxi",
            "age_years": 4.0,
            "accident_date": date(2026, 6, 15)
        }
    if "verification_results" not in st.session_state:
        st.session_state.verification_results = None

    # Page 6: Workshop Estimates
    if "workshop_items" not in st.session_state:
        st.session_state.workshop_items = []

    # Page 7: RAG Retrieval
    if "rag_query" not in st.session_state:
        st.session_state.rag_query = ""
    if "retrieved_chunks" not in st.session_state:
        st.session_state.retrieved_chunks = []

    # Page 8: Claim Estimation
    if "claim_calculation" not in st.session_state:
        st.session_state.claim_calculation = None

    # Page 9: AI Explanation
    if "final_report" not in st.session_state:
        st.session_state.final_report = None


def set_step(step_num: int):
    """Safely navigate to step 1..10."""
    if 1 <= step_num <= 10:
        st.session_state.current_step = step_num


def mark_step_completed(step_num: int, completed: bool = True):
    """Mark a step as finished or incomplete."""
    st.session_state.step_completed[step_num] = completed


def invalidate_image_dependents():
    """When vehicle image is modified, reset downstream detection, calculations, and reports."""
    st.session_state.damage_report = None
    st.session_state.annotated_image_rgb = None
    st.session_state.workshop_items = []
    st.session_state.retrieved_chunks = []
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    for s in range(2, 11):
        st.session_state.step_completed[s] = False


def invalidate_policy_dependents():
    """When policy is changed, reset verification, RAG, and reports."""
    st.session_state.verification_results = None
    st.session_state.retrieved_chunks = []
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    for s in [5, 7, 8, 9, 10]:
        st.session_state.step_completed[s] = False


def invalidate_workshop_dependents():
    """When workshop items change, recalculate settlement & reports."""
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    for s in [8, 9, 10]:
        st.session_state.step_completed[s] = False


def reset_all_state():
    """Wipe session state to fresh start."""
    st.session_state.clear()
    init_session_state()
