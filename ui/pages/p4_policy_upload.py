"""
ui/pages/p4_policy_upload.py

Page 1: Claim Intimation & Policy Upload
- Claimant identity & accident declaration (FNOL)
- Upload motor insurance schedule PDF or select pre-configured sample schedule
- PyMuPDF extraction via documents/schedule_parser.py
- Extracted schedule details review & verified badge
- Navigation to Step 2 (Policy Verification)
"""

from datetime import date
from pathlib import Path
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed, invalidate_policy_dependents
from documents.schedule_parser import parse_schedule, parse_text, ScheduleError
from rag.retrieve import INSURER_DISPLAY


SAMPLE_SCHEDULES = {
    "Bajaj General (Sample)": """Bajaj General Insurance Limited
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
""",
    "ICICI Lombard (Sample)": """ICICI Lombard General Insurance Company Limited
Motor Insurance Policy - Schedule
UIN: IRDAN115RP0017V01200102
Policy Number : 3001/2024/ICICI-998822
Name of Insured : Rahul Sharma
Period of Insurance : From 15/03/2026 To 14/03/2027
Make / Model : HONDA / CITY ZX
Registration No : DL 10 AB 1234
Date of Registration : 10/01/2022
Year of Manufacture : 2022
Total IDV : Rs. 8,50,000.00
Compulsory Deductible : Rs. 1,000
Voluntary Deductible : Rs. 0
Add-on Covers : Zero Depreciation, Engine Protect, Return to Invoice
""",
    "Tata AIG (Sample)": """Tata AIG General Insurance Company Limited
Auto Secure - Private Car Package Policy Schedule
UIN: IRDAN108RP0002V01200001
Policy No : 0158823901 00 000
Insured Name : Amit Kumar Patel
Period of Insurance : From 01/01/2026 To 31/12/2026
Make / Model : HYUNDAI / CRETA SX
Registration No : MH 02 CD 5678
Date of Registration : 20/04/2021
Year of Manufacture : 2021
Total IDV : Rs. 9,75,000.00
Compulsory Deductible : Rs. 1,000
Voluntary Deductible : Rs. 1,500
Add-on Covers : Depreciation Reimbursement, Tyre Protect, Key Replacement
"""
}

CAUSE_OPTIONS = [
    "Collision with external object / vehicle while driving",
    "Collision with external pillar / wall while parking",
    "Rear-ended by another vehicle in traffic",
    "Third-party graze / scratch while vehicle was parked",
    "Hit by flying stone / road debris",
    "Accidental rollover / ditch collision",
    "Other external accidental cause"
]


def render():
    render_page_title(
        step_num=1,
        title="Claim Intimation & Policy Upload",
        subtitle="Declare accident information and upload your motor insurance policy schedule"
    )

    u_input = st.session_state.user_verification_input
    parsed = st.session_state.parsed_schedule

    # ------------------------------------------------ 1. Claim Intimation Section
    with st.container(border=True):
        st.markdown("""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
            <div class="card-title" style="margin: 0;">
                <span>📝</span> Claimant & Incident Declaration (FNOL)
            </div>
            <span style="font-size: 0.75rem; color: #24C8FF; background: rgba(36,200,255,0.12); padding: 3px 8px; border-radius: 4px; font-weight: 600;">Declared Under Oath</span>
        </div>
        """, unsafe_allow_html=True)

        c_fn1, c_fn2 = st.columns(2)
        with c_fn1:
            claimant_name = st.text_input(
                "Claimant / Insured Name",
                value=u_input.get("name") or (parsed.get("insured_name") if parsed else "Asha Verma"),
                key="fnol_name",
                help="Full legal name of the policyholder or authorised driver"
            )
            v_model = st.text_input(
                "Vehicle Make and Model",
                value=u_input.get("model") or (f"{parsed.get('vehicle_make','')} {parsed.get('vehicle_model','')}".strip() if parsed else "MARUTI SUZUKI SWIFT VXI"),
                key="fnol_model",
                help="Make and model of the damaged vehicle"
            )
            v_plate = st.text_input(
                "Vehicle Registration Number",
                value=u_input.get("plate") or (parsed.get("registration_number") if parsed else "PB10AB1234"),
                key="fnol_plate",
                help="Vehicle license plate number"
            )

        with c_fn2:
            c_d, c_t = st.columns(2)
            with c_d:
                acc_date = st.date_input(
                    "Accident Date",
                    value=u_input.get("accident_date", date(2026, 6, 15)),
                    key="fnol_date"
                )
            with c_t:
                acc_time = st.text_input(
                    "Accident Time",
                    value=u_input.get("accident_time", "14:30"),
                    key="fnol_time"
                )
            
            acc_loc = st.text_input(
                "Accident Location",
                value=u_input.get("accident_location", "Sector 18, Noida / Delhi NCR"),
                key="fnol_loc"
            )
            
            curr_cause = u_input.get("cause", CAUSE_OPTIONS[0])
            cause_idx = CAUSE_OPTIONS.index(curr_cause) if curr_cause in CAUSE_OPTIONS else 0
            cause_dmg = st.selectbox(
                "Cause of Damage",
                CAUSE_OPTIONS,
                index=cause_idx,
                key="fnol_cause"
            )

        inc_desc = st.text_area(
            "Brief Incident Description",
            value=u_input.get("description", "Vehicle grazed external object causing visible panel dent and scratch while manoeuvring."),
            height=70,
            key="fnol_desc"
        )

        # Sync declarations back to session state
        u_input["name"] = claimant_name
        u_input["model"] = v_model
        u_input["plate"] = v_plate
        u_input["accident_date"] = acc_date
        u_input["accident_time"] = acc_time
        u_input["accident_location"] = acc_loc
        u_input["cause"] = cause_dmg
        u_input["description"] = inc_desc
        st.session_state.user_verification_input = u_input

    st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)

    # ------------------------------------------------ 2. Policy Schedule Upload & Preview
    col_upload, col_preview = st.columns([1, 1])

    with col_upload:
        with st.container(border=True):
            st.markdown("""
            <div style="font-size: 1.8rem; color: #FF5D70; margin-bottom: 6px;">📕</div>
            <div class="card-title">Upload Policy Document (PDF)</div>
            <div class="card-subtitle">Drag & drop or click to browse policy schedule PDF</div>
            """, unsafe_allow_html=True)

            uploaded_pdf = st.file_uploader(
                "Upload Schedule PDF",
                type=["pdf"],
                key="p4_pdf_uploader",
                label_visibility="collapsed"
            )

            if uploaded_pdf is not None:
                st.markdown("<div style='margin-top: 6px;'></div>", unsafe_allow_html=True)
                raw_pdf_bytes = uploaded_pdf.read()
                if st.button("📄 Extract from Uploaded PDF", type="primary", use_container_width=True):
                    with st.spinner("Extracting schedule data using PyMuPDF..."):
                        try:
                            parsed = parse_schedule(raw_pdf_bytes)
                            st.session_state.parsed_schedule = parsed
                            st.session_state.policy_source_label = uploaded_pdf.name
                            invalidate_policy_dependents()
                            mark_step_completed(1, True)
                            st.success(f"Successfully parsed {uploaded_pdf.name}!")
                            st.rerun()
                        except ScheduleError as se:
                            st.error(f"Extraction Error: {se}")
                        except Exception as e:
                            st.error(f"Failed to process PDF: {e}")

            st.markdown("""
            <div style="display: flex; align-items: center; margin: 18px 0 14px 0;">
                <div style="flex: 1; height: 1px; background: rgba(255,255,255,0.08);"></div>
                <div style="padding: 0 10px; color: #64748B; font-size: 0.75rem; text-transform: uppercase; font-weight: 600;">or use pre-loaded policy</div>
                <div style="flex: 1; height: 1px; background: rgba(255,255,255,0.08);"></div>
            </div>
            <div class="card-title" style="font-size: 0.95rem;">Select Sample Policy Schedule</div>
            <div class="card-subtitle">Try with a pre-loaded Indian motor policy schedule</div>
            """, unsafe_allow_html=True)

            sample_choice = st.selectbox(
                "Select sample policy schedule:",
                list(SAMPLE_SCHEDULES.keys()),
                key="p4_sample_sched_select",
                label_visibility="collapsed"
            )

            st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)
            if st.button("Load Sample Policy", key="p4_load_sample_btn", use_container_width=True):
                with st.spinner("Parsing sample schedule text..."):
                    sample_text = SAMPLE_SCHEDULES[sample_choice]
                    parsed = parse_text(sample_text)
                    st.session_state.parsed_schedule = parsed
                    st.session_state.policy_source_label = sample_choice
                    invalidate_policy_dependents()
                    mark_step_completed(1, True)
                    st.success(f"Loaded and extracted {sample_choice}!")
                    st.rerun()

    # ------------------------------------------------ Right Column: Preview & Review
    with col_preview:
        with st.container(border=True):
            parsed = st.session_state.parsed_schedule

            if parsed is not None:
                ins_display = parsed.get("insurer_display") or parsed.get("insurer") or "Insurance Provider"
                ptype = parsed.get("policy_type") or "Private Car Package Policy"
                
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                    <div>
                        <div style="font-size: 1.1rem; font-weight: 700; color: #24C8FF;">{ins_display}</div>
                        <div style="font-size: 0.8rem; color: #9AAEC9;">{ptype} - Schedule</div>
                    </div>
                    <span style="background: rgba(21, 217, 155, 0.15); color: #15D99B; border: 1px solid rgba(21, 217, 155, 0.4); padding: 4px 10px; border-radius: 6px; font-size: 0.72rem; font-weight: 600;">EXTRACTED ✓</span>
                </div>
                """, unsafe_allow_html=True)

                # Form fields matching reference UI
                c_r1, c_r2 = st.columns(2)
                with c_r1:
                    p_num = st.text_input("Policy Number", value=parsed.get("policy_number") or "OG-26-1234-5678-00000001", key="p4_edit_pnum")
                    i_name = st.text_input("Policyholder Name", value=parsed.get("insured_name") or "Asha Verma", key="p4_edit_name")
                    v_mdl = st.text_input("Vehicle Make & Model", value=f"{parsed.get('vehicle_make','') or ''} {parsed.get('vehicle_model','') or ''}".strip() or "MARUTI SUZUKI SWIFT VXI", key="p4_edit_model")
                    v_plt = st.text_input("Registration Plate", value=parsed.get("registration_number") or "PB10AB1234", key="p4_edit_plate")

                with c_r2:
                    idv_val = st.number_input("Insured Declared Value (IDV) ₹", value=float(parsed.get("idv") or 525000.0), step=10000.0, key="p4_edit_idv")
                    comp_ded = st.number_input("Applicable Deductible ₹", value=float(parsed.get("deductible") or 1000.0), step=500.0, key="p4_edit_ded")
                    start_d = str(parsed.get("policy_start") or "2026-03-01")
                    end_d = str(parsed.get("policy_end") or "2027-02-28")
                    st.text_input("Policy Period", value=f"{start_d} to {end_d}", disabled=True, key="p4_edit_dates")

                addons = parsed.get("addons", [])
                st.markdown(f"""
                <div style="margin-top: 12px; padding: 12px 14px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.06);">
                    <div style="font-size: 0.78rem; color: #9AAEC9; margin-bottom: 4px;">Identified Add-on Covers:</div>
                    <div style="color: #24C8FF; font-size: 0.85rem; font-weight: 500;">
                        {', '.join(addons) if addons else 'None listed on schedule'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Update session state with adjustments
                parsed["policy_number"] = p_num
                parsed["insured_name"] = i_name
                parsed["idv"] = idv_val
                parsed["deductible"] = comp_ded
                st.session_state.parsed_schedule = parsed
            else:
                st.markdown("""
                <div style="text-align: center; padding: 3.5rem 1.5rem; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%;">
                    <div style="font-size: 2.8rem; color: #64748B; margin-bottom: 12px;">📄</div>
                    <div class="card-title" style="justify-content: center; font-size: 1.1rem;">No Policy Uploaded</div>
                    <div class="card-subtitle" style="max-width: 320px; margin: 0 auto;">Upload your policy schedule PDF or load a sample on the left to view extracted fields.</div>
                </div>
                """, unsafe_allow_html=True)

    has_policy = (st.session_state.parsed_schedule is not None)
    if has_policy:
        mark_step_completed(1, True)

    render_nav_controls(
        prev_step=None,
        next_step=2 if has_policy else None,
        next_label="Proceed to Policy Verification ➔",
        disabled_next=not has_policy
    )
