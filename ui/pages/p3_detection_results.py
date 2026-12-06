"""
ui/pages/p3_detection_results.py

Page 5: Detection Results
- Side-by-side: Original Image vs Predicted Segmentation Mask
- 4 Metric Cards: Total Damages, Highest Confidence, Total Damage Area, Overall Severity
- Detailed Damage Instances Table with bounding boxes & severity badges
- Responsive horizontal scroll wrapper
- Navigation to Step 6 (Workshop Repair Estimates)
"""

import streamlit as st
from ui.components import render_page_title, render_nav_controls, get_severity_badge, render_metric_card
from ui.state import mark_step_completed


def render():
    render_page_title(
        step_num=5,
        title="Detection Results",
        subtitle="Detected damages with segmentation masks, severity and confidence"
    )

    if st.session_state.damage_report is None or st.session_state.annotated_image_rgb is None:
        st.warning("⚠️ No detection results available yet. Please run damage detection in Step 4.")
        render_nav_controls(prev_step=4, next_step=None)
        return

    rep = st.session_state.damage_report
    damages = rep.get("damages", [])
    count = len(damages)

    # ------------------------------------------------ Top Side-by-Side Images
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown('<div class="card-title">Original Vehicle Image</div>', unsafe_allow_html=True)
            st.image(st.session_state.original_image_rgb, use_container_width=True)

    with col2:
        with st.container(border=True):
            st.markdown('<div class="card-title">Detected Damage (Segmentation Mask)</div>', unsafe_allow_html=True)
            st.image(st.session_state.annotated_image_rgb, use_container_width=True)

    st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)

    # ------------------------------------------------ 4 Metric Summary Cards
    highest_conf = max((d["confidence"] for d in damages), default=0.0)
    total_area = rep.get("total_affected_area_pct", 0.0)
    overall_sev = rep.get("overall_severity", "none")

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card(
            label="Total Damages",
            value=str(count),
            subvalue="Instances detected",
            color="#24C8FF"
        )
    with m2:
        render_metric_card(
            label="Highest Confidence",
            value=f"{highest_conf:.2f}" if count > 0 else "0.00",
            subvalue="Model certainty",
            color="#8B3DFF"
        )
    with m3:
        render_metric_card(
            label="Total Damage Area",
            value=f"{total_area}%",
            subvalue="Of estimated car area",
            color="#24C8FF"
        )
    with m4:
        st.markdown(f"""
        <div class="metric-box">
            <div>
                <div class="metric-box-label">Overall Severity</div>
                <div style="margin-top: 6px;">{get_severity_badge(overall_sev)}</div>
            </div>
            <div style="font-size: 0.74rem; color: #9AAEC9; margin-top: 6px;">Automated assessment</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 1.25rem;'></div>", unsafe_allow_html=True)

    # ------------------------------------------------ Detailed Damage Table
    if damages:
        rows_html = []
        for i, d in enumerate(damages, 1):
            badge = get_severity_badge(d["severity"])
            bbox_str = f"[{d['bbox'][0]}, {d['bbox'][1]}, {d['bbox'][2]}, {d['bbox'][3]}]"
            row = (
                '<tr>'
                f'<td style="font-weight: 700; color: #24C8FF; padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06);">{i}</td>'
                f'<td style="font-weight: 600; text-transform: capitalize; padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06); color: #F4F7FF;">{d["type"]}</td>'
                f'<td style="font-family: monospace; color: #9AAEC9; padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06);">{d["confidence"]:.2f}</td>'
                f'<td style="color: #24C8FF; font-weight: 600; padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06);">{d["area_pct_of_car_estimate"]}%</td>'
                f'<td style="padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06);">{badge}</td>'
                f'<td style="font-family: monospace; font-size: 0.8rem; color: #9AAEC9; padding: 12px 14px; border-bottom: 1px solid rgba(255,255,255,0.06);">{bbox_str}</td>'
                '</tr>'
            )
            rows_html.append(row)

        table_content = (
            '<div class="table-responsive-wrapper">'
            '<table class="custom-table">'
            '<thead><tr>'
            '<th>#</th>'
            '<th>Damage Type</th>'
            '<th>Confidence</th>'
            '<th>Affected Area</th>'
            '<th>Severity</th>'
            '<th>Bounding Box [x1, y1, x2, y2]</th>'
            '</tr></thead>'
            f'<tbody>{"".join(rows_html)}</tbody>'
            '</table>'
            '</div>'
        )
    else:
        table_content = '<div style="padding: 1.5rem; color: #9AAEC9; background: #071426; border-radius: 8px; margin-top: 10px; text-align: center;">No damage instances detected above the confidence threshold.</div>'

    card_html = (
        '<div class="ui-card">'
        '<div class="card-title">Detected Damage Details</div>'
        '<div class="card-subtitle">Instance breakdown with polygon mask areas and confidence levels</div>'
        f'{table_content}'
        '<div style="margin-top: 1rem; font-size: 0.78rem; color: #64748B; font-style: italic;">'
        '* Note: Affected-area percentages are heuristic image-derived estimates based on the visible vehicle silhouette, not physical laser measurements.'
        '</div>'
        '</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)

    mark_step_completed(5, True)

    render_nav_controls(
        prev_step=4,
        next_step=6,
        next_label="Continue to Workshop Estimates ➔",
        disabled_next=False
    )
