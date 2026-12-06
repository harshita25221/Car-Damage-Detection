"""
ui/pages/p9_ai_explanation.py

Page 9: AI-Powered Claim Explanation
- 4 Internal Tabs: Explanation, Key Points, Citations, Next Steps
- Synthesizes detected damage, schedule facts, claim math, and RAG clauses
- Uses llm/report.py build_claim_report() with Anthropic Claude & automatic fallback
- Navigation to Page 10 (Export Final Report)
"""

import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed
from llm.report import build_claim_report
from ui.surveyor_chat import render_floating_surveyor_chat


def render():
    render_page_title(
        step_num=9,
        title="AI-Powered Claim Explanation",
        subtitle="Detailed guidance with policy references"
    )

    if st.session_state.claim_calculation is None:
        st.warning("⚠️ No claim calculation available yet. Please complete Step 8.")
        render_nav_controls(prev_step=8, next_step=None)
        return

    # Trigger report generation if not generated
    if st.session_state.final_report is None:
        with st.spinner("Synthesizing damage findings, policy clauses, and settlement calculation..."):
            dmg_rep = st.session_state.damage_report or {
                "damages": [{"type": "dent", "confidence": 0.88, "area_pct_of_car_estimate": 4.5, "severity": "moderate"}],
                "total_affected_area_pct": 4.5,
                "overall_severity": "moderate"
            }
            sched = dict(st.session_state.parsed_schedule or {
                "insurer": "bajaj_general",
                "insurer_display": "Bajaj General Insurance",
                "policy_type": "Private Car Package Policy",
                "idv": 525000.0,
                "deductible": 1000.0,
                "addons": ["Depreciation Shield"]
            })
            sched["vehicle_age_months"] = st.session_state.claim_calculation.get("age_months", 48.0)
            sched["deductible"] = st.session_state.claim_calculation.get("deductible", 1000.0)
            sched["idv"] = sched.get("idv", 525000.0)

            chunks = st.session_state.retrieved_chunks or []
            claim_items = st.session_state.workshop_items or []

            report_dict = build_claim_report(
                damage_report=dmg_rep,
                schedule=sched,
                claim_items=claim_items,
                chunks=chunks,
                use_llm=True
            )
            st.session_state.final_report = report_dict

    rep = st.session_state.final_report
    calc = st.session_state.claim_calculation
    chunks = st.session_state.retrieved_chunks or []
    mark_step_completed(9, True)

    # Status pill: Groq vs Template
    used_llm = rep.get("used_llm", False)
    engine_badge = '<span style="color: #24C8FF; background: rgba(36,200,255,0.12); padding: 4px 10px; border-radius: 9999px; font-weight: 600; font-size: 0.76rem;">⚡ Groq • GPT-OSS 120B</span>' if used_llm else '<span style="color: #F6B94B; background: rgba(246,185,75,0.12); padding: 4px 10px; border-radius: 9999px; font-weight: 600; font-size: 0.76rem;">⚡ Rule-Based Template Engine</span>'

    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.25rem;">
        <span style="font-size: 0.85rem; color: #9AAEC9;">Intelligence Provider:</span>
        {engine_badge}
    </div>
    """, unsafe_allow_html=True)

    if rep.get("warnings"):
        for w in rep["warnings"]:
            st.caption(f"ℹ️ {w}")

    # ------------------------------------------------ 4 Internal Tabs
    tab_exp, tab_key, tab_cit, tab_next = st.tabs([
        "Explanation",
        "Key Points",
        "Citations",
        "Next Steps"
    ])

    with tab_exp:
        # Claim Assessment Summary Card
        st.markdown("""
        <div class="ui-card" style="margin-bottom: 0.85rem;">
            <div class="card-title" style="color: #24C8FF; margin: 0;">
                <span>✨</span> Claim Assessment Summary
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(rep.get("text", ""))

        # Important Notes Card matching reference UI Panel 9
        st.markdown("""
        <div class="ui-card" style="border-left: 4px solid #F6B94B; margin-top: 1.25rem;">
            <div class="card-title" style="color: #F6B94B;">
                <span>⚠️</span> Important Notes
            </div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 8px; font-size: 0.86rem; color: #9AAEC9;">
                <div>• Standard motor depreciation applies to plastic, rubber, fiber, and glass components unless waived by an active zero-depreciation add-on.</div>
                <div>• All repairs must be carried out at an authorized network garage to ensure seamless cashless survey settlement.</div>
                <div>• Claim settlement remains subject to physical survey and approval by the insurance company's designated loss assessor.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with tab_key:
        key_card_html = (
            '<div class="ui-card">'
            '<div class="card-title">Key Financial & Policy Takeaways</div>'
            '<div style="display: flex; flex-direction: column; gap: 10px; margin-top: 12px; font-size: 0.88rem; color: #F4F7FF;">'
            + "".join(f'<div style="padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05);">{it}</div>' for it in [
                f'<strong>Gross Assessed Damage:</strong> <span style="color: #F4F7FF; font-family: monospace;">₹ {calc["gross_assessed"]:,.2f}</span>',
                f'<strong>Total Deductions (Depreciation + Excess):</strong> <span style="color: #FF5D70; font-family: monospace;">- ₹ {calc["depreciation_total"] + calc["deductible"]:,.2f}</span>',
                f'<strong>Net Insurance Settlement Projection:</strong> <span style="color: #15D99B; font-weight: 700; font-family: monospace;">₹ {calc["payable"]:,.2f}</span>',
                f'<strong>Vehicle Age at Loss:</strong> {calc.get("age_months", 0.0):.1f} months',
                f'<strong>Zero Depreciation Add-on:</strong> {"Applied (Zero deduction on plastic/rubber)" if calc.get("depreciation_addon_applied") else "Not Applied / Normal Depreciation"}'
            ]) +
            '</div>'
            '</div>'
        )
        st.markdown(key_card_html, unsafe_allow_html=True)

    with tab_cit:
        cit_items = []
        if chunks:
            for idx, ch in enumerate(chunks, 1):
                meta = ch.get("metadata", {})
                sec = meta.get("cover") or meta.get("section") or "Policy Condition"
                cit_items.append(
                    f'<div style="padding: 12px 14px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.06); margin-bottom: 10px;">'
                    f'<div style="display: flex; justify-content: space-between; margin-bottom: 4px;">'
                    f'<span style="font-weight: 700; color: #24C8FF;">[S{idx}] {sec}</span>'
                    f'<span style="font-size: 0.75rem; color: #9AAEC9;">Page {meta.get("page_start","?")} • {meta.get("doc_type","")}</span>'
                    f'</div>'
                    f'<div style="font-size: 0.82rem; color: #9AAEC9; line-height: 1.4;">{ch.get("text","")[:220]}...</div>'
                    f'</div>'
                )
        else:
            cit_items.append('<div style="color: #9AAEC9; padding: 10px;">No RAG citations retrieved.</div>')

        cit_card_html = (
            '<div class="ui-card">'
            '<div class="card-title">Supporting Policy Citations</div>'
            '<div class="card-subtitle">Excerpts from policy wordings and schedule</div>'
            + "".join(cit_items) +
            '</div>'
        )
        st.markdown(cit_card_html, unsafe_allow_html=True)

    with tab_next:
        st.markdown("""
        <div class="ui-card">
            <div class="card-title">Next Steps for Filing Claim</div>
            <div style="display: flex; flex-direction: column; gap: 14px; margin-top: 14px;">
                <div style="display: flex; gap: 14px; align-items: flex-start;">
                    <div style="background: #1677FF; color: white; border-radius: 50%; width: 26px; height: 26px; min-width: 26px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem;">1</div>
                    <div style="color: #F4F7FF; font-size: 0.88rem; line-height: 1.4;"><strong style="color: #24C8FF;">Register Claim with Insurer:</strong> Call your insurer's toll-free claim helpline or register via mobile app within 24-48 hours.</div>
                </div>
                <div style="display: flex; gap: 14px; align-items: flex-start;">
                    <div style="background: #1677FF; color: white; border-radius: 50%; width: 26px; height: 26px; min-width: 26px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem;">2</div>
                    <div style="color: #F4F7FF; font-size: 0.88rem; line-height: 1.4;"><strong style="color: #24C8FF;">Move Vehicle to Authorized Garage:</strong> Tow or drive the car to an approved network workshop for cashless claim settlement.</div>
                </div>
                <div style="display: flex; gap: 14px; align-items: flex-start;">
                    <div style="background: #1677FF; color: white; border-radius: 50%; width: 26px; height: 26px; min-width: 26px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem;">3</div>
                    <div style="color: #F4F7FF; font-size: 0.88rem; line-height: 1.4;"><strong style="color: #24C8FF;">Surveyor Inspection:</strong> The insurer's surveyor will physically inspect the vehicle and verify damage against this preliminary report.</div>
                </div>
                <div style="display: flex; gap: 14px; align-items: flex-start;">
                    <div style="background: #1677FF; color: white; border-radius: 50%; width: 26px; height: 26px; min-width: 26px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem;">4</div>
                    <div style="color: #F4F7FF; font-size: 0.88rem; line-height: 1.4;"><strong style="color: #24C8FF;">Documentation:</strong> Keep your Driving License, RC copy, Policy Certificate, and workshop repair estimate ready.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    render_nav_controls(
        prev_step=8,
        next_step=10,
        next_label="Proceed to Final Report ➔",
        disabled_next=False
    )

    # Floating Conversational AI Insurance Surveyor Chatbot
    render_floating_surveyor_chat()
