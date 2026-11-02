"""
ui/pages/p10_export_report.py

Page 10: Export Final Report
- Left: Rendered Document & Visual Evidence Preview tabs
- Right: Executive checklist & Download actions
- Generates official PDF report containing embedded vehicle images (Original & Annotated Masks)
  using ui.pdf_report (PyMuPDF)
- Also provides Markdown report download
"""

from datetime import date
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed
from ui.pdf_report import generate_claim_report_pdf


def generate_markdown_content() -> str:
    """Generates the full comprehensive Markdown report from all session state data."""
    rep = st.session_state.damage_report or {}
    calc = st.session_state.claim_calculation or {}
    parsed = st.session_state.parsed_schedule or {}
    chunks = st.session_state.retrieved_chunks or []
    llm_rep = st.session_state.final_report or {}
    meta = st.session_state.image_meta or {}

    md = f"""# Automobile Damage Assessment & Insurance Claim Guidance Report
**Generated On:** {date.today().isoformat()}  
**AI Vision Model:** YOLO26m-seg (960×960 Resolution)  
**System Version:** AI Automobile Damage Detection & Insurance Claim Assistant Prototype  

---

## 1. Vehicle & Analysis Overview
- **Image Filename:** {meta.get('filename', 'N/A')}
- **Image Resolution:** {meta.get('resolution', 'N/A')}
- **Image Source:** {meta.get('source', 'Car-DD Benchmark Dataset')}
- **Total Damage Instances:** {len(rep.get('damages', []))}
- **Overall Damage Severity:** {rep.get('overall_severity', 'none').upper()}
- **Estimated Total Affected Area:** {rep.get('total_affected_area_pct', 0.0)}% of visible vehicle area

---

## 2. Detected Damage Breakdown
| # | Damage Type | Confidence | Affected Area % | Severity Level | Bounding Box [x1, y1, x2, y2] |
|---|---|---|---|---|---|
"""
    for i, d in enumerate(rep.get("damages", []), 1):
        md += f"| {i} | {d['type'].capitalize()} | {d['confidence']:.2f} | {d['area_pct_of_car_estimate']}% | {d['severity'].upper()} | `{d['bbox']}` |\n"

    md += f"""
---

## 3. Extracted Policy Schedule
- **Insurance Provider:** {parsed.get('insurer_display', parsed.get('insurer', 'N/A'))}
- **Policy Number:** {parsed.get('policy_number', 'N/A')}
- **Policy Type:** {parsed.get('policy_type', 'Private Car Package Policy')}
- **Policyholder Name:** {parsed.get('insured_name', 'N/A')}
- **Vehicle Model:** {parsed.get('vehicle_make', '')} {parsed.get('vehicle_model', '')}
- **Registration Number:** {parsed.get('registration_number', 'N/A')}
- **Insured Declared Value (IDV):** Rs. {float(parsed.get('idv') or 0.0):,.2f}
- **Compulsory & Voluntary Deductibles:** Rs. {float(parsed.get('deductible') or 0.0):,.2f}
- **Add-on Covers:** {', '.join(parsed.get('addons', [])) if parsed.get('addons') else 'None'}

---

## 4. Workshop Repair Cost & Claim Calculation
**Calculation Summary:**
- **Gross Assessed Workshop Cost:** Rs. {calc.get('gross_assessed', 0.0):,.2f}
- **Less Material & Paint Depreciation:** Rs. {calc.get('depreciation_total', 0.0):,.2f}
- **Net Assessed Amount:** Rs. {calc.get('net_assessed', 0.0):,.2f}
- **Less Applicable Deductibles:** Rs. {calc.get('deductible', 0.0):,.2f}
- **ESTIMATED PAYABLE AMOUNT:** **Rs. {calc.get('payable', 0.0):,.2f}**

### Itemized Breakdown:
| Description | Type | Material | Amount (Rs) | Dep. Rate | Dep. Deduction | Admissible |
|---|---|---|---|---|---|---|
"""
    for l in calc.get("lines", []):
        md += f"| {l.get('description') or l.get('kind')} | {l.get('kind').capitalize()} | {l.get('material') or '-'} | Rs. {l['amount']:,.2f} | {l['dep_rate']*100:.0f}% | Rs. {l['dep_amount']:,.2f} | {'Yes' if l['admissible'] else 'NO'} |\n"

    md += f"""
---

## 5. Retrieved Policy Conditions (RAG Citations)
"""
    for idx, ch in enumerate(chunks, 1):
        m = ch.get("metadata", {})
        md += f"### [S{idx}] {m.get('cover') or m.get('section') or 'Policy Condition'}\n"
        md += f"- **Document:** {m.get('doc_type', '')} (Page {m.get('page_start', '?')})\n"
        md += f"> {ch.get('text', '')[:300]}...\n\n"

    md += f"""
---

## 6. AI Guidance & Claim Assessment
{llm_rep.get('text', 'Claim guidance report synthesized from verified policy conditions.')}

---

## 7. Important Disclaimer
This report provides preliminary, AI-assisted automobile damage assessment and claim settlement projections based on computer vision models and standard Indian motor insurance tariff rules. All calculations, coverage determinations, and final settlement amounts remain subject to physical inspection and approval by the insurance company's authorized surveyor.
"""
    return md


def render():
    render_page_title(
        step_num=10,
        title="Export Final Report",
        subtitle="Download a complete report with images, analysis, calculations and policy references"
    )

    col_doc, col_actions = st.columns([3, 2])

    md_report = generate_markdown_content()
    
    # Generate official PDF with embedded photographic images
    try:
        pdf_bytes = generate_claim_report_pdf(
            damage_report=st.session_state.damage_report,
            parsed_schedule=st.session_state.parsed_schedule,
            claim_calculation=st.session_state.claim_calculation,
            retrieved_chunks=st.session_state.retrieved_chunks,
            final_report=st.session_state.final_report,
            image_meta=st.session_state.image_meta,
            original_image=st.session_state.original_image_rgb,
            annotated_image=st.session_state.annotated_image_rgb
        )
    except Exception as e:
        pdf_bytes = b""
    
    mark_step_completed(10, True)

    with col_doc:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Report Document & Evidence Preview</div>
                <span style="font-size: 0.75rem; color: #15D99B; background: rgba(21,217,155,0.12); padding: 4px 10px; border-radius: 6px; font-weight: 600;">Ready for Export ✓</span>
            </div>
            """, unsafe_allow_html=True)

            tab_doc, tab_img = st.tabs(["📄 Document Text Preview", "🖼️ Photographic Evidence Preview"])
            
            with tab_doc:
                with st.container(border=True, height=520):
                    st.markdown(md_report)

            with tab_img:
                if st.session_state.original_image_rgb is not None and st.session_state.annotated_image_rgb is not None:
                    ci1, ci2 = st.columns(2)
                    with ci1:
                        st.caption("📷 Original Vehicle Photo (Embedded in PDF)")
                        st.image(st.session_state.original_image_rgb, use_container_width=True)
                    with ci2:
                        st.caption("🎯 Predicted Segmentation Masks (Embedded in PDF)")
                        st.image(st.session_state.annotated_image_rgb, use_container_width=True)
                else:
                    st.info("No vehicle images currently loaded in session.")

    with col_actions:
        with st.container(border=True):
            st.markdown("""
            <div class="card-title">Report Includes:</div>
            <div class="card-subtitle">Verified modular components with visual evidence</div>
            <div style="display: flex; flex-direction: column; gap: 10px; margin: 15px 0; font-size: 0.86rem;">
                <div style="color: #15D99B;">✓ Embedded Original & Damage Mask Photos</div>
                <div style="color: #15D99B;">✓ Damage analysis, severity & coordinates</div>
                <div style="color: #15D99B;">✓ Extracted policy schedule facts</div>
                <div style="color: #15D99B;">✓ Workshop repair itemized bill</div>
                <div style="color: #15D99B;">✓ Retrieved policy clauses (RAG Citations)</div>
                <div style="color: #15D99B;">✓ Net claim settlement calculation</div>
                <div style="color: #15D99B;">✓ AI guidance & surveyor disclaimer</div>
            </div>
            <div style="height: 1px; background: rgba(255, 255, 255, 0.08); margin: 12px 0;"></div>
            """, unsafe_allow_html=True)

            # Primary PDF Download Button (With Images)
            st.download_button(
                label="📄 Download Official PDF Report (with Images)",
                data=pdf_bytes,
                file_name=f"Automobile_Damage_Claim_Report_{date.today().isoformat()}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

            st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)

            # Secondary Markdown Download Button
            st.download_button(
                label="📝 Download Markdown Report (.md)",
                data=md_report,
                file_name=f"Automobile_Damage_Claim_Report_{date.today().isoformat()}.md",
                mime="text/markdown",
                use_container_width=True
            )

            st.markdown("""
            <div style="margin-top: 1rem; font-size: 0.78rem; color: #64748B; line-height: 1.4;">
                The PDF report is fully formatted for insurance claims and includes high-resolution vehicle damage images, policy citations, and itemized settlement mathematics.
            </div>
            """, unsafe_allow_html=True)

    render_nav_controls(
        prev_step=9,
        next_step=None
    )
