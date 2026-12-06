"""
app.py

AI-Powered Automobile Damage Detection and Insurance Claim Assistant
Main Application Router & Multi-Page Layout Manager

Recreates the reordered 10-step reference UI architecture:
1. Claim Intimation & Policy Upload
2. Policy Verification
3. Vehicle Image Input
4. Damage Detection (YOLO26m-seg at 960x960)
5. Detection Results
6. Workshop Repair Estimates
7. Relevant Policy Clauses (RAG)
8. Insurance Claim Estimation
9. AI-Powered Claim Explanation
10. Export Final Report
"""

import sys
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# Load environment configuration (.env)
load_dotenv()

# Ensure local imports resolve cleanly
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Streamlit Page Config (Must be called first)
st.set_page_config(
    page_title="AI Automobile Damage & Claim Assistant",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import and dynamically reload core UI modules so updates reflect immediately
import importlib
import ui.state
import ui.navigation
import ui.styles

importlib.reload(ui.state)
importlib.reload(ui.navigation)
importlib.reload(ui.styles)

from ui.styles import get_css
from ui.state import init_session_state
from ui.navigation import render_app_header, render_sidebar

# Import individual page renderers
from ui.pages import (
    p1_vehicle_input,
    p2_damage_detection,
    p3_detection_results,
    p4_policy_upload,
    p5_policy_verification,
    p6_workshop_estimates,
    p7_policy_retrieval,
    p8_claim_estimation,
    p9_ai_explanation,
    p10_export_report
)

# Ensure modified page modules reload dynamically on each rerun
for _mod in [
    p1_vehicle_input,
    p2_damage_detection,
    p3_detection_results,
    p4_policy_upload,
    p5_policy_verification,
    p6_workshop_estimates,
    p7_policy_retrieval,
    p8_claim_estimation,
    p9_ai_explanation,
    p10_export_report
]:
    importlib.reload(_mod)

# Apply global dark cinematic styling matching reference UI
st.markdown(get_css(), unsafe_allow_html=True)

# Initialize session state variables
init_session_state()

# Render persistent top header across all views
render_app_header()

# Render persistent left sidebar with the 10 workflow steps
render_sidebar()

# Page Routing based on active step (Reordered: 1. Policy & Intimation -> 2. Verification -> 3. Vehicle Image -> 4. Detection -> 5. Results -> 6..10)
PAGE_ROUTERS = {
    1: p4_policy_upload.render,
    2: p5_policy_verification.render,
    3: p1_vehicle_input.render,
    4: p2_damage_detection.render,
    5: p3_detection_results.render,
    6: p6_workshop_estimates.render,
    7: p7_policy_retrieval.render,
    8: p8_claim_estimation.render,
    9: p9_ai_explanation.render,
    10: p10_export_report.render
}

active_step = st.session_state.current_step
renderer = PAGE_ROUTERS.get(active_step, p4_policy_upload.render)

# Render selected page
renderer()
