"""
ui/pages/p2_damage_detection.py

Page 4: Analyzing Vehicle Damage with YOLO26m
- Left: Car preview card
- Right: Real execution stage checklist, waveform graphic, run button
- Runs detector.detect() at 960x960 using models/best_cardd_yolo26m_960_seg.pt
- Transitions to Step 5 (Detection Results)
"""

import time
from pathlib import Path
import cv2
import numpy as np
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed, set_step
from vision.detector import detect, MODEL_PATH, CONF, IMGSZ


def render():
    render_page_title(
        step_num=4,
        title="Analyzing Image with YOLO26m",
        subtitle="Detecting and segmenting car damages at 960 × 960 resolution..."
    )

    if st.session_state.original_image_rgb is None:
        st.warning("⚠️ No vehicle image has been selected yet. Please return to Step 3.")
        render_nav_controls(prev_step=3, next_step=None)
        return

    col_img, col_status = st.columns([1, 1])

    with col_img:
        with st.container(border=True):
            st.markdown('<div class="card-title">Vehicle Image for Analysis</div>', unsafe_allow_html=True)
            st.image(st.session_state.original_image_rgb, use_container_width=True)
            meta = st.session_state.image_meta or {}
            st.caption(f"Source: {meta.get('source', 'Unknown')} • File: {meta.get('filename', 'Unknown')}")

    with col_status:
        with st.container(border=True):
            st.markdown("""
            <div class="card-title">Execution Pipeline Status</div>
            <div class="card-subtitle">Ultralytics YOLO26m Segmentation Engine</div>
            """, unsafe_allow_html=True)

            stages_placeholder = st.empty()
            has_results = (st.session_state.damage_report is not None)

            if not has_results:
                stages_placeholder.markdown("""
                <div style="display: flex; flex-direction: column; gap: 10px; margin: 15px 0;">
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 1. Preprocessing image (960×960 RGB conversion)</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 2. Running YOLO26m-seg model checkpoint</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 3. Detecting damage instances (6 classes)</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 4. Generating segmentation masks</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 5. Calculating car area & severity levels</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 6. Finalizing results...</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                rep = st.session_state.damage_report
                count = len(rep.get("damages", []))
                stages_placeholder.markdown(f"""
                <div style="display: flex; flex-direction: column; gap: 10px; margin: 15px 0;">
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 1. Preprocessing image (960×960 RGB conversion)</div>
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 2. Running YOLO26m-seg model checkpoint</div>
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 3. Detecting damage instances ({count} found)</div>
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 4. Generating segmentation masks</div>
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 5. Calculating car area & severity levels</div>
                    <div style="color: #15D99B; font-size: 0.88rem; font-weight: 600;">✓ 6. Results prepared successfully!</div>
                </div>
                """, unsafe_allow_html=True)

            # Trigger execution button
            run_btn = st.button("🚀 Run Damage Detection", type="primary", use_container_width=True, key="p2_run_detection_btn")

            if run_btn:
                stages_placeholder.markdown("""
                <div style="display: flex; flex-direction: column; gap: 10px; margin: 15px 0;">
                    <div style="color: #24C8FF; font-size: 0.88rem; font-weight: 600;">🔄 1. Preprocessing image...</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 2. Running YOLO26m-seg model checkpoint</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 3. Detecting damage instances (6 classes)</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 4. Generating segmentation masks</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 5. Calculating car area & severity levels</div>
                    <div style="color: #9AAEC9; font-size: 0.88rem;">⚪ 6. Finalizing results...</div>
                </div>
                """, unsafe_allow_html=True)

                with st.spinner("AI is analyzing the image at 960×960 resolution... This may take a few seconds."):
                    try:
                        # Convert RGB back to BGR for OpenCV / YOLO detector
                        img_rgb = st.session_state.original_image_rgb
                        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)

                        rep, annotated_bgr = detect(img_bgr, conf=CONF, imgsz=IMGSZ)

                        st.session_state.damage_report = rep
                        st.session_state.annotated_image_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)
                        mark_step_completed(4, True)
                        mark_step_completed(5, True)

                        st.success("Damage detection completed successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Inference error: {e}")

            st.markdown("""
            <div style="margin-top: 1rem; text-align: center;">
                <div class="wave-container">
                    <div class="wave-bar"></div>
                    <div class="wave-bar"></div>
                    <div class="wave-bar"></div>
                    <div class="wave-bar"></div>
                    <div class="wave-bar"></div>
                </div>
                <div style="font-size: 0.82rem; color: #9AAEC9;">
                    Model: <span style="color: #24C8FF; font-family: monospace;">best_cardd_yolo26m_960_seg.pt</span> (960×960)
                </div>
            </div>
            """, unsafe_allow_html=True)

    render_nav_controls(
        prev_step=3,
        next_step=5 if has_results else None,
        next_label="View Detection Results ➔",
        disabled_next=not has_results
    )
