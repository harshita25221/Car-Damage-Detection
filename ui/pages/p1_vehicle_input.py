"""
ui/pages/p1_vehicle_input.py

Page 3: Vehicle Image Input
- Upload Image (Drag & drop or browse)
- Take Live Photo (real st.camera_input)
- Select from Car-DD sample images gallery
- Selected image preview & metadata card
- Downstream invalidation and navigation to Step 4 (Damage Detection)
"""

from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed, invalidate_image_dependents, set_step


def render():
    render_page_title(
        step_num=3,
        title="Vehicle Image Input",
        subtitle="Upload an image, take a live photo, or select from sample images"
    )

    col_a, col_b, col_c = st.columns([1, 1, 1])

    # ------------------------------------------------------------- Card A: Upload
    with col_a:
        with st.container(border=True):
            st.markdown("""
            <div style="font-size: 2rem; color: #24C8FF; margin-bottom: 6px;">☁️</div>
            <div class="card-title">Upload Image</div>
            <div class="card-subtitle">Drag & drop or click to browse</div>
            <div style="font-size: 0.75rem; color: #64748B; margin-bottom: 10px;">Supports: JPG, PNG, JPEG (Max 10MB)</div>
            """, unsafe_allow_html=True)

            uploaded = st.file_uploader(
                "Choose file",
                type=["jpg", "jpeg", "png", "webp"],
                key="p1_file_uploader",
                label_visibility="collapsed"
            )

            if uploaded is not None:
                bytes_data = uploaded.read()
                nparr = np.frombuffer(bytes_data, np.uint8)
                img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if img_bgr is not None:
                    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
                    h, w = img_bgr.shape[:2]
                    st.session_state.original_image_rgb = img_rgb
                    st.session_state.selected_image_source = "upload"
                    st.session_state.selected_image_path = uploaded.name
                    st.session_state.image_meta = {
                        "filename": uploaded.name,
                        "resolution": f"{w} × {h} px",
                        "filesize": f"{len(bytes_data)/1024:.1f} KB",
                        "source": "Uploaded File"
                    }
                    invalidate_image_dependents()
                    mark_step_completed(3, True)
                    st.success(f"Loaded: {uploaded.name}")

    # -------------------------------------------------------- Card B: Camera Input
    with col_b:
        with st.container(border=True):
            st.markdown("""
            <div style="font-size: 2rem; color: #8B3DFF; margin-bottom: 6px;">📷</div>
            <div class="card-title">Take Live Photo</div>
            <div class="card-subtitle">Use your device camera</div>
            <div style="font-size: 0.75rem; color: #64748B; margin-bottom: 10px;">Capture damage directly from vehicle</div>
            """, unsafe_allow_html=True)

            camera_photo = st.camera_input("Open Camera", key="p1_camera_input", label_visibility="collapsed")
            if camera_photo is not None:
                bytes_data = camera_photo.read()
                nparr = np.frombuffer(bytes_data, np.uint8)
                img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if img_bgr is not None:
                    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
                    h, w = img_bgr.shape[:2]
                    st.session_state.original_image_rgb = img_rgb
                    st.session_state.selected_image_source = "camera"
                    st.session_state.selected_image_path = "camera_capture.jpg"
                    st.session_state.image_meta = {
                        "filename": "camera_capture.jpg",
                        "resolution": f"{w} × {h} px",
                        "filesize": f"{len(bytes_data)/1024:.1f} KB",
                        "source": "Live Camera Capture"
                    }
                    invalidate_image_dependents()
                    mark_step_completed(3, True)
                    st.success("Captured photo successfully!")

    # -------------------------------------------------------- Card C: Sample Images
    samples_dir = Path("data/samples")
    sample_files = sorted(list(samples_dir.glob("*.jpg")) + list(samples_dir.glob("*.png"))) if samples_dir.exists() else []

    with col_c:
        with st.container(border=True):
            st.markdown("""
            <div style="font-size: 2rem; color: #15D99B; margin-bottom: 6px;">🖼️</div>
            <div class="card-title">Sample Images</div>
            <div class="card-subtitle">Choose from pre-loaded Car-DD samples</div>
            <div style="font-size: 0.75rem; color: #64748B; margin-bottom: 10px;">Real automobile damage instances</div>
            """, unsafe_allow_html=True)

            if sample_files:
                sample_names = [f.name for f in sample_files]
                
                # Default selection to current or first
                current_choice = st.session_state.selected_image_path if st.session_state.selected_image_source == "sample" else sample_names[0]
                curr_idx = sample_names.index(current_choice) if current_choice in sample_names else 0

                chosen_sample = st.selectbox(
                    "Select Car-DD sample image:",
                    sample_names,
                    index=curr_idx,
                    key="p1_sample_select",
                    label_visibility="collapsed"
                )

                st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)
                if st.button("Load Selected Sample", key="p1_load_sample_btn", use_container_width=True):
                    chosen_path = samples_dir / chosen_sample
                    img_bgr = cv2.imread(str(chosen_path))
                    if img_bgr is not None:
                        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
                        h, w = img_bgr.shape[:2]
                        st.session_state.original_image_rgb = img_rgb
                        st.session_state.selected_image_source = "sample"
                        st.session_state.selected_image_path = chosen_sample
                        st.session_state.image_meta = {
                            "filename": chosen_sample,
                            "resolution": f"{w} × {h} px",
                            "filesize": f"{chosen_path.stat().st_size/1024:.1f} KB",
                            "source": "Car-DD Benchmark Dataset"
                        }
                        invalidate_image_dependents()
                        mark_step_completed(3, True)
                        st.success(f"Loaded sample: {chosen_sample}")
                        st.rerun()
            else:
                st.warning("No sample images found in data/samples/.")

    # ------------------------------------------------------------- Lower Section: Preview
    if st.session_state.original_image_rgb is not None:
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        col_img, col_info = st.columns([3, 2])

        with col_img:
            with st.container(border=True):
                st.markdown('<div class="card-title" style="margin-bottom: 10px;">Selected Vehicle Image Preview</div>', unsafe_allow_html=True)
                st.image(st.session_state.original_image_rgb, use_container_width=True)

        with col_info:
            with st.container(border=True):
                meta = st.session_state.image_meta or {}
                st.markdown(f"""
                <div class="card-title">Image Information</div>
                <div style="display: flex; flex-direction: column; gap: 14px; margin-top: 14px;">
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 8px;">
                        <span style="color: #9AAEC9; font-size: 0.85rem;">File Name:</span>
                        <span style="color: #F4F7FF; font-weight: 600; font-family: monospace;">{meta.get('filename', 'Unknown')}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 8px;">
                        <span style="color: #9AAEC9; font-size: 0.85rem;">Resolution:</span>
                        <span style="color: #24C8FF; font-weight: 600;">{meta.get('resolution', 'Unknown')}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 8px;">
                        <span style="color: #9AAEC9; font-size: 0.85rem;">File Size:</span>
                        <span style="color: #F4F7FF;">{meta.get('filesize', 'Unknown')}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 8px;">
                        <span style="color: #9AAEC9; font-size: 0.85rem;">Source:</span>
                        <span style="color: #15D99B; font-weight: 600;">{meta.get('source', 'Unknown')}</span>
                    </div>
                </div>
                <div style="margin-top: 1.5rem; background: rgba(36,200,255,0.08); border: 1px solid rgba(36,200,255,0.25); border-radius: 8px; padding: 12px 14px; font-size: 0.82rem; color: #9AAEC9;">
                    ✓ Image ready for YOLO26m instance segmentation inference.
                </div>
                """, unsafe_allow_html=True)

        render_nav_controls(
            prev_step=2,
            next_step=4,
            next_label="Next: Damage Detection ➔",
            disabled_next=False
        )
    else:
        st.info("👆 Please upload an image, capture a live photo, or load a sample image above to proceed.")
        render_nav_controls(prev_step=2, next_step=4, disabled_next=True)
