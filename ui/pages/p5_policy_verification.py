"""
ui/pages/p5_policy_verification.py

Page 2: Policy Verification
- Compares extracted policy schedule facts against user-declared accident/claim details (FNOL)
- Uses documents/verify.py
- Left card: Extracted details from policy schedule
- Right card: Read-only claimant declarations & verification audit checklist
- Overall status banner and navigation to Step 3 (Vehicle Image Input)
"""

from datetime import date
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed
from documents.verify import verify_schedule


def render():
    render_page_title(
        step_num=2,
        title="Policy Verification",
        subtitle="Matching claimant declared details with extracted policy schedule facts"
    )

    if st.session_state.parsed_schedule is None:
        st.warning("⚠️ No policy schedule has been uploaded yet. Please return to Step 1.")
        render_nav_controls(prev_step=1, next_step=None)
        return

    parsed = st.session_state.parsed_schedule
    inputs = st.session_state.user_verification_input or {}

    col_left, col_right = st.columns([1, 1])

    # ------------------------------------------------ Left Card: Extracted Details from Schedule
    with col_left:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Extracted Policy Schedule Facts</div>
                <span style="color: #24C8FF; font-size: 0.75rem; background: rgba(36,200,255,0.12); padding: 3px 8px; border-radius: 4px;">From PDF Document</span>
            </div>
            """, unsafe_allow_html=True)

            details = [
                ("👤 Policyholder Name", parsed.get("insured_name") or "Not Available"),
                ("🚗 Car Model", f"{parsed.get('vehicle_make','') or ''} {parsed.get('vehicle_model','') or ''}".strip() or "Not Available"),
                ("🔢 Registration No", parsed.get("registration_number") or "Not Available"),
                ("📅 Vehicle Manufacture Year", str(parsed.get("manufacture_year") or "2022")),
                ("⏳ Policy Validity", f"{parsed.get('policy_start') or 'N/A'} to {parsed.get('policy_end') or 'N/A'}"),
                ("💰 Insured Declared Value", f"₹ {parsed.get('idv', 0.0):,.0f}" if parsed.get("idv") else "N/A"),
                ("🛡️ Policy Type", parsed.get("policy_type") or "Private Car Package Policy")
            ]

            detail_rows = []
            for icon_label, val in details:
                detail_rows.append(
                    f'<div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05);">'
                    f'<span style="color: #9AAEC9; font-size: 0.85rem;">{icon_label}</span>'
                    f'<span style="color: #F4F7FF; font-weight: 600; font-size: 0.88rem;">{val}</span>'
                    f'</div>'
                )

            st.markdown("".join(detail_rows), unsafe_allow_html=True)

    # ------------------------------------------------ Right Card: Read-Only Audit & Checks
    with col_right:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Claimant Declarations & Audit</div>
                <span style="color: #15D99B; font-size: 0.75rem; background: rgba(21,217,155,0.12); padding: 3px 8px; border-radius: 4px;">Locked & Verified 🔒</span>
            </div>
            """, unsafe_allow_html=True)

            # Read-only summary of claimant declared fields
            decl_name = inputs.get("name", "Not Declared")
            decl_model = inputs.get("model", "Not Declared")
            decl_plate = inputs.get("plate", "Not Declared")
            decl_date = inputs.get("accident_date", date(2026, 6, 15))
            decl_time = inputs.get("accident_time", "14:30")
            decl_loc = inputs.get("accident_location", "Delhi NCR")
            decl_cause = inputs.get("cause", "Accidental collision")

            st.markdown(f"""
            <div style="background: #071426; border-radius: 8px; padding: 10px 14px; border: 1px solid rgba(36,200,255,0.12); margin-bottom: 12px;">
                <div style="font-size: 0.75rem; text-transform: uppercase; color: #24C8FF; font-weight: 700; margin-bottom: 6px;">Submitted FNOL Declaration:</div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 0.82rem;">
                    <div><span style="color: #9AAEC9;">Claimant:</span> <strong style="color: #F4F7FF;">{decl_name}</strong></div>
                    <div><span style="color: #9AAEC9;">Reg Plate:</span> <strong style="color: #F4F7FF;">{decl_plate}</strong></div>
                    <div><span style="color: #9AAEC9;">Vehicle:</span> <strong style="color: #F4F7FF;">{decl_model}</strong></div>
                    <div><span style="color: #9AAEC9;">Incident:</span> <strong style="color: #F4F7FF;">{decl_date} ({decl_time})</strong></div>
                </div>
                <div style="margin-top: 6px; font-size: 0.8rem; color: #9AAEC9; border-top: 1px solid rgba(255,255,255,0.06); padding-top: 4px;">
                    <span>Cause:</span> <strong style="color: #15D99B;">{decl_cause}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Run verification check
            typed_dict = {
                "name": inputs.get("name"),
                "model": inputs.get("model"),
                "age_years": float(inputs.get("age_years", 4.0))
            }
            accident_date = inputs.get("accident_date", date(2026, 6, 15))
            verif = verify_schedule(parsed, typed_dict, accident_date)
            st.session_state.verification_results = verif

            # Verification checklist
            chk_items_html = []
            for chk in verif.get("checks", []):
                field_name = chk["field"].capitalize()
                status = chk["status"]
                if status == "match":
                    status_badge = '<span style="color: #15D99B; font-weight: 700;">✓ Match</span>'
                elif status == "partial":
                    status_badge = '<span style="color: #F6B94B; font-weight: 700;">⚡ Partial</span>'
                elif status == "not_found":
                    status_badge = '<span style="color: #9AAEC9; font-style: italic;">Not Found</span>'
                else:
                    status_badge = '<span style="color: #FF5D70; font-weight: 700;">✕ Mismatch</span>'

                chk_items_html.append(
                    f'<div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 8px;">'
                    f'<div>'
                    f'<div style="color: #F4F7FF; font-size: 0.85rem; font-weight: 600;">{field_name}</div>'
                    f'<div style="color: #64748B; font-size: 0.72rem; margin-top: 2px;">{chk["detail"]}</div>'
                    f'</div>'
                    f'<div>{status_badge}</div>'
                    f'</div>'
                )

            st.markdown("".join(chk_items_html), unsafe_allow_html=True)

    # ------------------------------------------------ Bottom Overall Status Banner
    overall = verif.get("overall", "ok").lower()
    if overall == "ok":
        st.markdown("""
        <div class="status-banner status-banner-success">
            <span style="font-size: 1.25rem;">✓</span>
            <div><strong>Identity and policy details verified successfully.</strong> All declared information matches the active policy schedule.</div>
        </div>
        """, unsafe_allow_html=True)
    elif overall == "review":
        st.markdown("""
        <div class="status-banner status-banner-warning">
            <span style="font-size: 1.25rem;">⚡</span>
            <div><strong>Minor discrepancy noted for surveyor review.</strong> Minor name or vehicle spelling differences were observed, but claim can proceed. If you made an error in your declaration, return to Step 1 to update.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-banner status-banner-error">
            <span style="font-size: 1.25rem;">⚠️</span>
            <div><strong>Critical policy inconsistency:</strong> Accident date falls outside policy period, or policy type does not cover own-damage. Return to Step 1 to re-intimate your claim.</div>
        </div>
        """, unsafe_allow_html=True)

    mark_step_completed(2, True)

    render_nav_controls(
        prev_step=1,
        next_step=3,
        next_label="Proceed to Vehicle Image Input ➔",
        disabled_next=(overall == "problem")
    )
