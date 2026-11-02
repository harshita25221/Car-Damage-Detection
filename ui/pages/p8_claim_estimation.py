"""
ui/pages/p8_claim_estimation.py

Page 8: Insurance Claim Estimation
- Deterministic calculation using llm/rules.py compute_claim()
- Left: Estimation breakdown rows + Large Green Estimated Payable Card
- Right: Donut chart displaying Cost Distribution (Payable vs Depreciation vs Deductible)
- Itemized line breakdown expander & navigation to Page 9
"""

import streamlit as st

from ui.components import render_page_title, render_nav_controls, render_cost_donut_chart
from ui.state import mark_step_completed
from llm.rules import compute_claim


def render():
    render_page_title(
        step_num=8,
        title="Insurance Claim Estimation",
        subtitle="Calculate the payable amount based on policy terms and detected damages"
    )

    items = st.session_state.workshop_items
    if not items:
        st.warning("⚠️ No workshop repair items entered. Please add estimate items in Step 6.")
        render_nav_controls(prev_step=6, next_step=None)
        return

    parsed = st.session_state.parsed_schedule or {}
    deductible = float(parsed.get("deductible") or 1000.0)
    idv = float(parsed.get("idv") or 525000.0)
    addons = parsed.get("addons") or []
    
    # Calculate vehicle age in months
    user_inputs = st.session_state.user_verification_input or {}
    age_years = float(user_inputs.get("age_years", 4.0))
    age_months = age_years * 12.0

    # Execute deterministic calculation
    calc = compute_claim(
        items=items,
        age_months=age_months,
        deductible=deductible,
        idv=idv,
        addons=addons
    )
    st.session_state.claim_calculation = calc
    mark_step_completed(8, True)

    col_breakdown, col_donut = st.columns([1, 1])

    # ------------------------------------------------ Left: Estimation Breakdown
    with col_breakdown:
        with st.container(border=True):
            gross = calc["gross_assessed"]
            dep = calc["depreciation_total"]
            net = calc["net_assessed"]
            ded = calc["deductible"]
            payable = calc["payable"]

            rows = [
                ("Total Repair Cost (Workshop Estimate)", f"₹ {gross:,.0f}", "#F4F7FF"),
                ("Material & Paint Depreciation", f"- ₹ {dep:,.0f}", "#FF5D70"),
                ("Net Assessed Amount", f"₹ {net:,.0f}", "#24C8FF"),
                ("Compulsory & Voluntary Deductible", f"- ₹ {ded:,.0f}", "#FF5D70"),
            ]

            row_htmls = []
            for label, val, color in rows:
                row_htmls.append(
                    f'<div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">'
                    f'<span style="color: #9AAEC9; font-size: 0.88rem;">{label}</span>'
                    f'<span style="color: {color}; font-weight: 700; font-size: 1rem; font-family: monospace;">{val}</span>'
                    f'</div>'
                )

            hero_html = (
                '<div class="payable-hero-card">'
                '<div style="display: flex; justify-content: space-between; align-items: center;">'
                '<div>'
                '<div style="font-size: 0.8rem; text-transform: uppercase; color: #9AAEC9; letter-spacing: 0.06em; font-weight: 600;">Estimated Payable Amount</div>'
                '<div style="font-size: 0.74rem; color: #64748B;">Net claim approval projection</div>'
                '</div>'
                f'<div class="payable-hero-val">₹ {payable:,.0f}</div>'
                '</div>'
                '</div>'
            )

            st.markdown(
                '<div class="card-title">Estimation Breakdown</div>'
                '<div class="card-subtitle">Deterministic formula: Gross - Depreciation - Deductible = Payable</div>'
                + "".join(row_htmls)
                + hero_html,
                unsafe_allow_html=True
            )

            if calc.get("notes"):
                st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
                for n in calc["notes"]:
                    st.info(f"ℹ️ {n}")

    # ------------------------------------------------ Right: Donut Chart
    with col_donut:
        with st.container(border=True):
            st.markdown("""
            <div class="card-title">Cost Distribution</div>
            <div class="card-subtitle">Breakdown of gross repair charges</div>
            """, unsafe_allow_html=True)

            # Render Donut Chart
            fig = render_cost_donut_chart(payable=payable, depreciation=dep, deductible=ded)
            st.pyplot(fig, use_container_width=True)

            # Legend items matching reference UI
            pct_payable = (payable / gross * 100) if gross > 0 else 0.0
            pct_dep = (dep / gross * 100) if gross > 0 else 0.0
            pct_ded = (ded / gross * 100) if gross > 0 else 0.0

            legend_html = f"""
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 10px; height: 10px; border-radius: 50%; background: #15D99B;"></div>
                        <span style="font-size: 0.84rem; color: #F4F7FF;">Payable Amount</span>
                    </div>
                    <span style="font-size: 0.84rem; font-weight: 700; color: #15D99B; font-family: monospace;">{pct_payable:.1f}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 10px; height: 10px; border-radius: 50%; background: #F6B94B;"></div>
                        <span style="font-size: 0.84rem; color: #F4F7FF;">Depreciation Deduction</span>
                    </div>
                    <span style="font-size: 0.84rem; font-weight: 700; color: #F6B94B; font-family: monospace;">{pct_dep:.1f}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #071426; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 10px; height: 10px; border-radius: 50%; background: #1677FF;"></div>
                        <span style="font-size: 0.84rem; color: #F4F7FF;">Deductible (Customer Excess)</span>
                    </div>
                    <span style="font-size: 0.84rem; font-weight: 700; color: #24C8FF; font-family: monospace;">{pct_ded:.1f}%</span>
                </div>
            </div>
            """
            st.markdown(legend_html, unsafe_allow_html=True)

    # ------------------------------------------------ Itemized Line Table
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    with st.expander("📋 View Itemized Calculation Lines", expanded=False):
        st.dataframe([
            {
                "Description": l.get("description") or l.get("kind"),
                "Type": l.get("kind").capitalize(),
                "Material": l.get("material") or "-",
                "Estimated Amount (₹)": f"₹{l['amount']:,.2f}",
                "Depreciation Rate": f"{l['dep_rate']*100:.0f}%",
                "Depreciation Deduction (₹)": f"₹{l['dep_amount']:,.2f}",
                "Admissible": "Yes" if l["admissible"] else "NO",
                "Policy Note": l["note"] or "Standard coverage"
            }
            for l in calc["lines"]
        ], use_container_width=True)

    render_nav_controls(
        prev_step=7,
        next_step=9,
        next_label="Generate AI Explanation ➔",
        disabled_next=False
    )
