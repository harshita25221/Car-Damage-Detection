"""
ui/components.py

Reusable UI widgets:
- Page title banners
- Metric cards
- Severity badges
- Donut chart generator (Matplotlib dark theme)
- Navigation footer buttons (Back / Next)
"""

from typing import Optional
import io
import matplotlib.pyplot as plt
import streamlit as st
from ui.state import set_step


def render_page_title(step_num: int, title: str, subtitle: str):
    """Renders the top banner for each page matching the reference UI."""
    st.markdown(f"""
    <div class="page-title-banner">
        <div>
            <span class="page-badge-num">{step_num}</span>
            <h2 class="page-title-text">{title}</h2>
        </div>
        <p class="page-subtitle-text">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def get_severity_badge(severity: str) -> str:
    s = (severity or "none").lower()
    if s == "high":
        return '<span class="badge-high">⚠️ HIGH</span>'
    elif s == "moderate":
        return '<span class="badge-moderate">⚡ MODERATE</span>'
    elif s == "low":
        return '<span class="badge-low">✓ LOW</span>'
    return '<span class="badge-none">NONE</span>'


def render_metric_card(label: str, value: str, subvalue: Optional[str] = None, color: str = "#24C8FF"):
    st.markdown(f"""
    <div class="metric-box">
        <div>
            <div class="metric-box-label">{label}</div>
            <div class="metric-box-value" style="color: {color};">{value}</div>
        </div>
        {f'<div style="font-size: 0.74rem; color: #9AAEC9; margin-top: 6px;">{subvalue}</div>' if subvalue else '<div style="margin-top: 6px;"></div>'}
    </div>
    """, unsafe_allow_html=True)


def render_nav_controls(
    prev_step: Optional[int] = None,
    next_step: Optional[int] = None,
    next_label: str = "Next Step ➔",
    disabled_next: bool = False
):
    """Renders persistent Back / Next navigation buttons at the bottom of each page."""
    st.markdown("<div style='margin-top: 2rem; border-top: 1px solid rgba(255, 255, 255, 0.06); padding-top: 1.25rem;'></div>", unsafe_allow_html=True)
    
    if prev_step is not None and next_step is not None:
        c_prev, c_space, c_next = st.columns([1.5, 3, 2])
        with c_prev:
            if st.button("⬅ Back", key=f"btn_prev_{prev_step}", use_container_width=True):
                set_step(prev_step)
                st.rerun()
        with c_next:
            if st.button(
                next_label,
                key=f"btn_next_{next_step}",
                type="primary",
                disabled=disabled_next,
                use_container_width=True
            ):
                set_step(next_step)
                st.rerun()
    elif prev_step is not None:
        c_prev, _ = st.columns([1.5, 5])
        with c_prev:
            if st.button("⬅ Back", key=f"btn_prev_{prev_step}", use_container_width=True):
                set_step(prev_step)
                st.rerun()
    elif next_step is not None:
        _, c_next = st.columns([5, 2])
        with c_next:
            if st.button(
                next_label,
                key=f"btn_next_{next_step}",
                type="primary",
                disabled=disabled_next,
                use_container_width=True
            ):
                set_step(next_step)
                st.rerun()


def render_cost_donut_chart(payable: float, depreciation: float, deductible: float) -> plt.Figure:
    """
    Renders a dark-themed donut chart matching the reference UI Panel 8 (Cost Distribution).
    Colors:
    - Payable: #15D99B (Green)
    - Depreciation: #F6B94B (Amber/Orange)
    - Deductible: #1677FF (Primary Blue)
    """
    values = [payable, depreciation, deductible]
    total = sum(values) if sum(values) > 0 else 1.0
    colors = ['#15D99B', '#F6B94B', '#1677FF']

    fig, ax = plt.subplots(figsize=(4.5, 4.5), facecolor='none')
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    
    wedges, texts = ax.pie(
        values,
        labels=None,
        colors=colors,
        startangle=90,
        wedgeprops=dict(width=0.36, edgecolor='#0D1B30', linewidth=2.5)
    )

    # Center circle text for donut hole with total amount
    ax.text(
        0, 0, f"₹{total:,.0f}\nTotal Cost",
        ha='center', va='center',
        fontsize=12, fontweight='bold', color='#F4F7FF',
        fontfamily='sans-serif'
    )

    ax.axis('equal')
    plt.tight_layout(pad=0.5)
    return fig
