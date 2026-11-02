"""
ui/pages/p5_policy_verification.py

Page 5: Policy Verification
- Compares extracted policy schedule facts against user-entered accident/vehicle details
- Uses documents/verify.py
- Left card: Extracted details
- Right card: Verification status checklist (Match, Review, Mismatch)
- Overall status banner and navigation to Page 6
"""

from datetime import date
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed
from documents.verify import verify_schedule


def render():
    render_page_title(
        step_num=5,
        title="Policy Verification",
        subtitle="Matching extracted policy details with vehicle and accident information"
    )

    if st.session_state.parsed_schedule is None:
        st.warning("⚠️ No policy schedule extracted yet. Please upload or load a policy in Step 4.")
        render_nav_controls(prev_step=4, next_step=None)
        return

    parsed = st.session_state.parsed_schedule
    inputs = st.session_state.user_verification_input

    col_left, col_right = st.columns([1, 1])

    # ------------------------------------------------ Left Card: Extracted Details
    with col_left:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Extracted Policy Details</div>
                <span style="color: #24C8FF; font-size: 0.75rem; background: rgba(36,200,255,0.12); padding: 3px 8px; border-radius: 4px;">From Policy Schedule</span>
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

    # ------------------------------------------------ Right Card: User Input & Verification
    with col_right:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Verification Check</div>
                <span style="color: #15D99B; font-size: 0.75rem; background: rgba(21,217,155,0.12); padding: 3px 8px; border-radius: 4px;">Automated Consistency</span>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("✏️ Edit User Verification Inputs", expanded=False):
                u_name = st.text_input("Claimant Name", value=inputs.get("name", parsed.get("insured_name") or "Asha Verma"))
                u_model = st.text_input("Claimant Vehicle Model", value=inputs.get("model", f"{parsed.get('vehicle_make','') or ''} {parsed.get('vehicle_model','') or ''}".strip() or "Maruti Suzuki Swift Vxi"))
                u_age = st.number_input("Vehicle Age (Years)", min_value=0.0, max_value=25.0, value=float(inputs.get("age_years", 4.0)), step=0.5)
                u_date = st.date_input("Date of Accident / Loss", value=inputs.get("accident_date", date(2026, 6, 15)))

                inputs["name"] = u_name
                inputs["model"] = u_model
                inputs["age_years"] = u_age
                inputs["accident_date"] = u_date
                st.session_state.user_verification_input = inputs

            # Run verification check
            typed_dict = {
                "name": inputs.get("name"),
                "model": inputs.get("model"),
                "age_years": inputs.get("age_years")
            }
            accident_date = inputs.get("accident_date", date(2026, 6, 15))
            verif = verify_schedule(parsed, typed_dict, accident_date)
            st.session_state.verification_results = verif

            # Checklist matching reference UI Panel 5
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
            <div><strong>Vehicle and policy details are valid.</strong> You can now proceed to add workshop repair estimates.</div>
        </div>
        """, unsafe_allow_html=True)
    elif overall == "review":
        st.markdown("""
        <div class="status-banner status-banner-warning">
            <span style="font-size: 1.25rem;">⚡</span>
            <div><strong>Some policy details require review.</strong> Differences were noticed in naming or vehicle model, but you can continue.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-banner status-banner-error">
            <span style="font-size: 1.25rem;">⚠️</span>
            <div><strong>Critical policy inconsistency:</strong> Accident date falls outside policy period or policy does not cover own-damage.</div>
        </div>
        """, unsafe_allow_html=True)

    mark_step_completed(5, True)

    render_nav_controls(
        prev_step=4,
        next_step=6,
        next_label="Proceed to Workshop Estimates ➔",
        disabled_next=False
    )
