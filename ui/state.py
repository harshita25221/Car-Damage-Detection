"""
ui/state.py

Centralized Streamlit session_state initialization, getters/setters,
and dependency-aware invalidation helpers.
"""

from datetime import date
from typing import Any, Dict, List, Optional
import streamlit as st


STEPS_METADATA = [
    {"num": 1, "id": "p4_policy_upload", "title": "Claim Intimation & Policy Upload", "sub": "Incident & Policy Upload", "icon": "📝"},
    {"num": 2, "id": "p5_policy_verification", "title": "Policy Verification", "sub": "Claimant & Cover Audit", "icon": "🛡️"},
    {"num": 3, "id": "p1_vehicle_input", "title": "Vehicle Image Input", "sub": "Upload / Camera / Samples", "icon": "🚗"},
    {"num": 4, "id": "p2_damage_detection", "title": "Damage Detection", "sub": "YOLO26m Execution", "icon": "⚡"},
    {"num": 5, "id": "p3_detection_results", "title": "Detection Results", "sub": "Masks, Bboxes & Severity", "icon": "📊"},
    {"num": 6, "id": "p6_workshop_estimates", "title": "Workshop Estimates", "sub": "Repair Items & Costs", "icon": "🔧"},
    {"num": 7, "id": "p7_policy_retrieval", "title": "Policy Retrieval (RAG)", "sub": "Insurer Clauses", "icon": "🔍"},
    {"num": 8, "id": "p8_claim_estimation", "title": "Claim Estimation", "sub": "Settlement Math", "icon": "💰"},
    {"num": 9, "id": "p9_ai_explanation", "title": "AI Explanation", "sub": "Citations & Guidance", "icon": "🤖"},
    {"num": 10, "id": "p10_export_report", "title": "Export Report", "sub": "Official PDF & Markdown", "icon": "📑"},
]


def init_session_state():
    """Ensure all required keys exist in session_state."""
    if "current_step" not in st.session_state:
        st.session_state.current_step = 1

    if "step_completed" not in st.session_state:
        st.session_state.step_completed = {i: False for i in range(1, 11)}

    # Step 1: Claim Intimation & Policy Schedule
    if "user_verification_input" not in st.session_state:
        st.session_state.user_verification_input = {
            "name": "",
            "plate": "",
            "model": "",
            "age_years": 4.0,
            "accident_date": date(2026, 6, 15),
            "accident_time": "14:30",
            "accident_location": "New Delhi / NCR",
            "cause": "Accidental external collision while parking / driving",
            "description": "Vehicle grazed a pillar / third-party vehicle causing bumper dent and panel scratch."
        }
    if "policy_pdf_bytes" not in st.session_state:
        st.session_state.policy_pdf_bytes = None
    if "parsed_schedule" not in st.session_state:
        st.session_state.parsed_schedule = None
    if "policy_source_label" not in st.session_state:
        st.session_state.policy_source_label = "None"

    # Step 2: Policy Verification
    if "verification_results" not in st.session_state:
        st.session_state.verification_results = None

    # Step 3: Vehicle Image Input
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

    # Step 4 & 5: Damage Detection & Results
    if "damage_report" not in st.session_state:
        st.session_state.damage_report = None
    if "annotated_image_rgb" not in st.session_state:
        st.session_state.annotated_image_rgb = None
    if "is_detecting" not in st.session_state:
        st.session_state.is_detecting = False

    # Step 6: Workshop Estimates
    if "workshop_items" not in st.session_state:
        st.session_state.workshop_items = []

    # Step 7: RAG Retrieval
    if "rag_query" not in st.session_state:
        st.session_state.rag_query = ""
    if "retrieved_chunks" not in st.session_state:
        st.session_state.retrieved_chunks = []

    # Step 8: Claim Estimation
    if "claim_calculation" not in st.session_state:
        st.session_state.claim_calculation = None

    # Step 9: AI Explanation & Surveyor Chatbot
    if "final_report" not in st.session_state:
        st.session_state.final_report = None
    if "surveyor_chat_open" not in st.session_state:
        st.session_state.surveyor_chat_open = False
    if "surveyor_chat_history" not in st.session_state:
        st.session_state.surveyor_chat_history = []
    if "surveyor_confirm_clear" not in st.session_state:
        st.session_state.surveyor_confirm_clear = False


def set_step(step_num: int):
    """Safely navigate to step 1..10."""
    if 1 <= step_num <= 10:
        st.session_state.current_step = step_num


def mark_step_completed(step_num: int, completed: bool = True):
    """Mark a step as finished or incomplete."""
    st.session_state.step_completed[step_num] = completed


def invalidate_policy_dependents():
    """When policy or claimant declaration changes, reset verification and downstream RAG / calculation."""
    st.session_state.verification_results = None
    st.session_state.retrieved_chunks = []
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    st.session_state.surveyor_chat_history = []
    for s in [2, 7, 8, 9, 10]:
        st.session_state.step_completed[s] = False


def invalidate_image_dependents():
    """When vehicle image is modified, reset downstream detection, workshop bill, calculations, and reports."""
    st.session_state.damage_report = None
    st.session_state.annotated_image_rgb = None
    st.session_state.workshop_items = []
    st.session_state.retrieved_chunks = []
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    st.session_state.surveyor_chat_history = []
    for s in range(4, 11):
        st.session_state.step_completed[s] = False


def invalidate_workshop_dependents():
    """When workshop items change, recalculate settlement & reports."""
    st.session_state.claim_calculation = None
    st.session_state.final_report = None
    st.session_state.surveyor_chat_history = []
    for s in [8, 9, 10]:
        st.session_state.step_completed[s] = False


def reset_all_state():
    """Wipe session state to fresh start."""
    st.session_state.clear()
    init_session_state()
