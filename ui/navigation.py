"""
ui/navigation.py

Renders the persistent top header and left sidebar navigation system.
Directly matches the visual structure and tokens of the reference UI.
"""

import streamlit as st
from ui.state import STEPS_METADATA, set_step, reset_all_state


def render_app_header():
    """Renders the top application header seen in the reference UI."""
    st.markdown("""
    <div class="app-header">
        <div class="app-header-left">
            <div class="app-header-icon">🚗</div>
            <div>
                <h1 class="app-header-title">AI Automobile Damage Detection & Insurance Claim Assistant</h1>
                <p class="app-header-subtitle">Detect Damage • Analyze Policy • Estimate Claim • Get AI Guidance</p>
            </div>
        </div>
        <div class="app-header-right">
            <div class="model-badge">
                <span>⚡</span> YOLO26m-seg (960)
            </div>
            <div class="tech-pill">YOLO + RAG + LLM</div>
            <div class="user-avatar">U</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Renders the persistent left sidebar with 10 interactive workflow steps."""
    with st.sidebar:
        # App Branding
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 1.25rem; padding: 0 4px;">
            <div style="font-size: 1.8rem; filter: drop-shadow(0 0 8px rgba(36,200,255,0.4));">🛡️</div>
            <div>
                <div style="font-weight: 700; font-size: 1.05rem; color: #F4F7FF; letter-spacing: -0.01em;">Auto Claim AI</div>
                <div style="font-size: 0.72rem; color: #24C8FF; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">Intelligent Assessor</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Progress Indicator
        current_step = st.session_state.current_step
        completed_count = sum(1 for v in st.session_state.step_completed.values() if v)
        progress_pct = int((completed_count / 10.0) * 100)

        st.markdown(f"""
        <div style="background: rgba(13, 27, 48, 0.7); border: 1px solid rgba(36, 200, 255, 0.15); border-radius: 10px; padding: 10px 14px; margin-bottom: 1.25rem;">
            <div style="display: flex; justify-content: space-between; font-size: 0.78rem; color: #9AAEC9; margin-bottom: 6px;">
                <span>Workflow Progress</span>
                <span style="color: #24C8FF; font-weight: 600;">Step {current_step} of 10 ({progress_pct}%)</span>
            </div>
            <div style="background: rgba(255, 255, 255, 0.08); height: 6px; border-radius: 9999px; overflow: hidden;">
                <div style="background: linear-gradient(90deg, #1677FF 0%, #24C8FF 100%); width: {progress_pct}%; height: 100%; border-radius: 9999px; transition: width 0.3s ease;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='font-size: 0.72rem; text-transform: uppercase; color: #64748B; font-weight: 700; letter-spacing: 0.08em; margin-bottom: 8px; padding-left: 6px;'>Navigation Steps</div>", unsafe_allow_html=True)

        # Interactive Step Buttons (Styled cleanly through ui/styles.py)
        for step in STEPS_METADATA:
            num = step["num"]
            is_active = (num == current_step)
            is_done = st.session_state.step_completed.get(num, False)

            # Icon / Status indicator
            status_indicator = "✓" if is_done else ""
            button_label = f"{step['icon']} {num}. {step['title']}  {status_indicator}".strip()

            if st.button(
                button_label,
                key=f"nav_btn_{num}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                set_step(num)
                st.rerun()

        # Footer Actions
        st.markdown("<div style='margin-top: 1rem; border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 0.75rem;'></div>", unsafe_allow_html=True)
        if st.button("🔄 Reset Entire Session", key="sidebar_reset_btn", use_container_width=True):
            reset_all_state()
            st.rerun()

        st.caption("AI Automobile Damage & Claim Prototype • YOLO26m + RAG + Deterministic Engine")
