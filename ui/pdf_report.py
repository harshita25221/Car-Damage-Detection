"""
ui/pdf_report.py

High-quality PDF report generation for the Automobile Damage Assessment &
Insurance Claim Assistant application.
Uses PyMuPDF (fitz) and Pillow to generate a multi-page, formatted PDF
containing:
1. Executive Header & Metadata
2. Side-by-side Visual Evidence (Original Photo vs Predicted Segmentation Masks)
3. Detected Damage Instances Table (with bounding boxes, severity, and confidence)
4. Extracted Policy Schedule Details
5. Workshop Repair Estimates & Deterministic Claim Settlement Calculation
6. Retrieved Policy Conditions (RAG Citations)
7. AI Claim Guidance, Explanation, & Next Steps
8. Legal & Surveyor Physical Inspection Disclaimer
9. Professional Headers, Footers, and Page Numbers
"""

from datetime import date
import io
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from PIL import Image
import pymupdf


# Color Palette (RGB tuples 0.0 - 1.0)
COLOR_DARK_NAVY = (9 / 255, 23 / 255, 43 / 255)       # #09172B
COLOR_CARD_BG   = (13 / 255, 27 / 255, 48 / 255)      # #0D1B30
COLOR_BLUE      = (22 / 255, 119 / 255, 255 / 255)    # #1677FF
COLOR_CYAN      = (36 / 255, 200 / 255, 255 / 255)    # #24C8FF
COLOR_GREEN     = (21 / 255, 217 / 255, 155 / 255)    # #15D99B
COLOR_AMBER     = (246 / 255, 185 / 255, 75 / 255)    # #F6B94B
COLOR_RED       = (255 / 255, 93 / 255, 112 / 255)    # #FF5D70
COLOR_TEXT_MAIN = (20 / 255, 30 / 255, 45 / 255)      # Dark text for white paper
COLOR_TEXT_MUTED= (100 / 255, 116 / 255, 139 / 255)  # Slate
COLOR_BG_LIGHT  = (248 / 255, 250 / 255, 252 / 255)  # Very light grey
COLOR_BORDER    = (226 / 255, 232 / 255, 240 / 255)  # Slate 200


def _image_to_bytes(img_obj) -> Optional[bytes]:
    """Converts a numpy array, PIL Image, or bytes to JPEG bytes."""
    if img_obj is None:
        return None
    try:
        if isinstance(img_obj, bytes):
            return img_obj
        if isinstance(img_obj, np.ndarray):
            pil_img = Image.fromarray(img_obj)
        elif isinstance(img_obj, Image.Image):
            pil_img = img_obj
        else:
            return None
        
        # Ensure RGB
        if pil_img.mode != "RGB":
            pil_img = pil_img.convert("RGB")
            
        buf = io.BytesIO()
        pil_img.save(buf, format="JPEG", quality=90)
        return buf.getvalue()
    except Exception:
        return None


class PDFReportGenerator:
    """Multi-page executive PDF report builder using PyMuPDF."""

    def __init__(self):
        self.doc = pymupdf.open()
        self.page_w = 595.3  # A4 width
        self.page_h = 841.9  # A4 height
        self.margin_x = 36.0 # 0.5 inch
        self.margin_bottom = 50.0
        self.content_w = self.page_w - (self.margin_x * 2) # 523.3
        self.cur_y = 36.0
        self.current_page = None
        self._new_page()

    def _new_page(self):
        """Creates a new A4 page and resets current Y cursor."""
        self.current_page = self.doc.new_page(width=self.page_w, height=self.page_h)
        self.cur_y = 36.0

    def check_space(self, needed_h: float):
        """Ensures enough vertical space exists on the current page; breaks page if needed."""
        if self.cur_y + needed_h > (self.page_h - self.margin_bottom):
            self._new_page()

    def draw_top_header(self, title: str, subtitle: str, ref_id: str, date_str: str):
        """Draws top executive banner."""
        banner_h = 74.0
        rect = pymupdf.Rect(0, 0, self.page_w, banner_h)
        self.current_page.draw_rect(rect, color=None, fill=COLOR_DARK_NAVY)

        # Decorative left accent strip
        accent_rect = pymupdf.Rect(0, 0, 6, banner_h)
        self.current_page.draw_rect(accent_rect, color=None, fill=COLOR_BLUE)

        # Title and Subtitle
        self.current_page.insert_text(
            (self.margin_x, 30),
            title,
            fontsize=13.5,
            fontname="helv",
            color=(1.0, 1.0, 1.0)
        )
        self.current_page.insert_text(
            (self.margin_x, 48),
            subtitle,
            fontsize=8.5,
            fontname="helv",
            color=COLOR_CYAN
        )

        # Right-aligned metadata
        right_text_x = self.page_w - self.margin_x - 140
        self.current_page.insert_text(
            (right_text_x, 30),
            f"Date: {date_str}",
            fontsize=8.5,
            fontname="helv",
            color=(1.0, 1.0, 1.0)
        )
        self.current_page.insert_text(
            (right_text_x, 46),
            f"Ref: {ref_id}",
            fontsize=8.0,
            fontname="helv",
            color=COLOR_CYAN
        )

        self.cur_y = banner_h + 16.0

    def draw_section_heading(self, section_num: str, title: str):
        """Draws a numbered section heading with icon and bottom rule."""
        self.check_space(38.0)
        y = self.cur_y

        # Badge pill
        badge_w = 22.0
        badge_h = 16.0
        badge_rect = pymupdf.Rect(self.margin_x, y, self.margin_x + badge_w, y + badge_h)
        self.current_page.draw_rect(badge_rect, color=None, fill=COLOR_BLUE)
        self.current_page.insert_text(
            (self.margin_x + 6, y + 12),
            section_num,
            fontsize=9.0,
            fontname="helv",
            color=(1.0, 1.0, 1.0)
        )

        # Section title text
        self.current_page.insert_text(
            (self.margin_x + badge_w + 8, y + 13),
            title,
            fontsize=11.5,
            fontname="helv",
            color=COLOR_DARK_NAVY
        )

        # Subtle bottom divider line
        divider_y = y + badge_h + 6
        self.current_page.draw_line(
            pymupdf.Point(self.margin_x, divider_y),
            pymupdf.Point(self.page_w - self.margin_x, divider_y),
            color=COLOR_BORDER,
            width=1.0
        )

        self.cur_y = divider_y + 10.0

    def draw_key_value_grid(self, items: List[Tuple[str, str]], cols: int = 2):
        """Draws key-value pairs formatted neatly in 2 or 3 columns."""
        row_count = (len(items) + cols - 1) // cols
        block_h = row_count * 22.0 + 8.0
        self.check_space(block_h)

        col_w = self.content_w / cols
        y_start = self.cur_y

        for idx, (label, val) in enumerate(items):
            c = idx % cols
            r = idx // cols
            x = self.margin_x + (c * col_w)
            y = y_start + (r * 22.0)

            # Draw light background box for each cell
            cell_rect = pymupdf.Rect(x, y, x + col_w - 6, y + 18.0)
            self.current_page.draw_rect(cell_rect, color=None, fill=COLOR_BG_LIGHT)
            self.current_page.draw_rect(cell_rect, color=COLOR_BORDER, width=0.5)

            # Label
            self.current_page.insert_text(
                (x + 6, y + 12),
                label,
                fontsize=7.8,
                fontname="helv",
                color=COLOR_TEXT_MUTED
            )
            # Value (right-aligned in cell)
            val_str = str(val)[:30]
            val_len = pymupdf.get_text_length(val_str, fontname="helv", fontsize=8.2)
            self.current_page.insert_text(
                (x + col_w - 12 - val_len, y + 12),
                val_str,
                fontsize=8.2,
                fontname="helv",
                color=COLOR_DARK_NAVY
            )

        self.cur_y = y_start + block_h + 6.0

    def draw_evidence_images(self, orig_bytes: Optional[bytes], ann_bytes: Optional[bytes]):
        """Draws original image and annotated segmentation mask side-by-side with frames."""
        img_box_h = 175.0
        self.check_space(img_box_h + 30.0)

        box_w = (self.content_w - 14.0) / 2.0
        y = self.cur_y

        r1 = pymupdf.Rect(self.margin_x, y, self.margin_x + box_w, y + img_box_h)
        r2 = pymupdf.Rect(self.margin_x + box_w + 14.0, y, self.page_w - self.margin_x, y + img_box_h)

        # Draw backgrounds & frames
        self.current_page.draw_rect(r1, color=COLOR_BORDER, fill=COLOR_BG_LIGHT, width=1)
        self.current_page.draw_rect(r2, color=COLOR_BORDER, fill=COLOR_BG_LIGHT, width=1)

        # Insert original image
        if orig_bytes:
            # Leave room for header/caption
            img_rect1 = pymupdf.Rect(r1.x0 + 4, r1.y0 + 20, r1.x1 - 4, r1.y1 - 6)
            try:
                self.current_page.insert_image(img_rect1, stream=orig_bytes, keep_proportion=True)
            except Exception:
                pass
        self.current_page.insert_text(
            (r1.x0 + 10, r1.y0 + 14),
            "Original Vehicle Image",
            fontsize=8.5,
            fontname="helv",
            color=COLOR_DARK_NAVY
        )

        # Insert annotated damage mask
        if ann_bytes:
            img_rect2 = pymupdf.Rect(r2.x0 + 4, r2.y0 + 20, r2.x1 - 4, r2.y1 - 6)
            try:
                self.current_page.insert_image(img_rect2, stream=ann_bytes, keep_proportion=True)
            except Exception:
                pass
        self.current_page.insert_text(
            (r2.x0 + 10, r2.y0 + 14),
            "Detected Damage (Segmentation Masks & Boxes)",
            fontsize=8.5,
            fontname="helv",
            color=COLOR_BLUE
        )

        self.cur_y = y + img_box_h + 16.0

    def draw_table(
        self,
        headers: List[str],
        rows: List[List[str]],
        col_ratios: List[float],
        align_right_cols: Optional[List[int]] = None
    ):
        """Draws a clean, styled table with proper cell heights and page-break support."""
        if not rows:
            return

        align_right_cols = align_right_cols or []
        col_widths = [self.content_w * r for r in col_ratios]
        header_h = 22.0
        row_h = 19.0

        # Ensure space for header + at least 2 rows
        self.check_space(header_h + (row_h * 2))

        # Draw Header
        y = self.cur_y
        hdr_rect = pymupdf.Rect(self.margin_x, y, self.margin_x + self.content_w, y + header_h)
        self.current_page.draw_rect(hdr_rect, color=None, fill=COLOR_DARK_NAVY)

        cur_x = self.margin_x
        for i, (hdr, w) in enumerate(zip(headers, col_widths)):
            text_x = cur_x + 6
            if i in align_right_cols:
                tl = pymupdf.get_text_length(hdr, fontname="helv", fontsize=7.8)
                text_x = cur_x + w - 6 - tl
            self.current_page.insert_text(
                (text_x, y + 15),
                hdr,
                fontsize=7.8,
                fontname="helv",
                color=(1.0, 1.0, 1.0)
            )
            cur_x += w

        y += header_h
        self.cur_y = y

        # Draw Rows
        for r_idx, row in enumerate(rows):
            self.check_space(row_h)
            y = self.cur_y

            # Alternating background fill
            fill_color = COLOR_BG_LIGHT if (r_idx % 2 == 1) else (1.0, 1.0, 1.0)
            row_rect = pymupdf.Rect(self.margin_x, y, self.margin_x + self.content_w, y + row_h)
            self.current_page.draw_rect(row_rect, color=None, fill=fill_color)
            self.current_page.draw_line(
                pymupdf.Point(self.margin_x, y + row_h),
                pymupdf.Point(self.margin_x + self.content_w, y + row_h),
                color=COLOR_BORDER,
                width=0.5
            )

            cur_x = self.margin_x
            for c_idx, (cell_val, w) in enumerate(zip(row, col_widths)):
                val_str = str(cell_val)
                text_color = COLOR_DARK_NAVY
                
                # Check for severity or status coloring
                if val_str.upper() in ["HIGH", "NO"]:
                    text_color = (0.85, 0.1, 0.1)
                elif val_str.upper() in ["MODERATE"]:
                    text_color = (0.85, 0.5, 0.0)
                elif val_str.upper() in ["LOW", "YES"]:
                    text_color = (0.05, 0.65, 0.35)

                text_x = cur_x + 6
                if c_idx in align_right_cols:
                    tl = pymupdf.get_text_length(val_str, fontname="helv", fontsize=7.8)
                    text_x = cur_x + w - 6 - tl

                self.current_page.insert_text(
                    (text_x, y + 13),
                    val_str,
                    fontsize=7.8,
                    fontname="helv",
                    color=text_color
                )
                cur_x += w

            self.cur_y = y + row_h

        self.cur_y += 12.0

    def draw_claim_hero_card(
        self,
        gross: float,
        depreciation: float,
        deductible: float,
        payable: float
    ):
        """Draws the primary financial settlement hero card."""
        card_h = 70.0
        self.check_space(card_h + 10.0)

        card_rect = pymupdf.Rect(self.margin_x, self.cur_y, self.margin_x + self.content_w, self.cur_y + card_h)
        # Gradient-like background
        self.current_page.draw_rect(card_rect, color=COLOR_GREEN, fill=(0.93, 0.99, 0.96), width=1.2)

        # Left: Financial formula summary
        y = self.cur_y
        self.current_page.insert_text(
            (self.margin_x + 16, y + 20),
            "ESTIMATED INSURANCE CLAIM SETTLEMENT",
            fontsize=9.0,
            fontname="helv",
            color=(0.1, 0.45, 0.25)
        )
        formula_str = f"Gross: Rs. {gross:,.2f}  |  Depreciation: - Rs. {depreciation:,.2f}  |  Deductible: - Rs. {deductible:,.2f}"
        self.current_page.insert_text(
            (self.margin_x + 16, y + 36),
            formula_str,
            fontsize=8.0,
            fontname="helv",
            color=COLOR_TEXT_MUTED
        )
        self.current_page.insert_text(
            (self.margin_x + 16, y + 52),
            "* Preliminary AI projection subject to authorized physical surveyor approval.",
            fontsize=7.2,
            fontname="helv",
            color=COLOR_TEXT_MUTED
        )

        # Right: Big prominent payable amount
        amt_str = f"Rs. {payable:,.2f}"
        tl = pymupdf.get_text_length(amt_str, fontname="helv", fontsize=20.0)
        right_x = self.page_w - self.margin_x - 18 - tl
        self.current_page.insert_text(
            (right_x, y + 42),
            amt_str,
            fontsize=20.0,
            fontname="helv",
            color=(0.05, 0.65, 0.35)
        )
        self.current_page.insert_text(
            (right_x, y + 56),
            "Estimated Payable Amount",
            fontsize=7.5,
            fontname="helv",
            color=COLOR_TEXT_MUTED
        )

        self.cur_y += card_h + 14.0

    def draw_rag_citations(self, chunks: List[Dict]):
        """Draws retrieved RAG clauses with document citation badges."""
        if not chunks:
            return

        for idx, ch in enumerate(chunks, 1):
            meta = ch.get("metadata", {})
            sec = meta.get("cover") or meta.get("section") or "Policy Condition"
            doc_type = meta.get("doc_type", "wording").capitalize()
            page = meta.get("page_start", "?")
            text = ch.get("text", "")[:280].strip()

            box_h = 56.0
            self.check_space(box_h + 6.0)

            rect = pymupdf.Rect(self.margin_x, self.cur_y, self.margin_x + self.content_w, self.cur_y + box_h)
            self.current_page.draw_rect(rect, color=COLOR_BORDER, fill=COLOR_BG_LIGHT, width=0.8)

            # Badge pill
            badge_rect = pymupdf.Rect(rect.x0 + 8, rect.y0 + 8, rect.x0 + 36, rect.y0 + 22)
            self.current_page.draw_rect(badge_rect, color=None, fill=COLOR_BLUE)
            self.current_page.insert_text(
                (badge_rect.x0 + 5, badge_rect.y0 + 10),
                f"[S{idx}]",
                fontsize=7.5,
                fontname="helv",
                color=(1.0, 1.0, 1.0)
            )

            # Title
            self.current_page.insert_text(
                (rect.x0 + 44, rect.y0 + 18),
                f"{sec}  (Page {page} • {doc_type})",
                fontsize=8.5,
                fontname="helv",
                color=COLOR_DARK_NAVY
            )

            # Excerpt text box
            text_rect = pymupdf.Rect(rect.x0 + 8, rect.y0 + 26, rect.x1 - 8, rect.y1 - 4)
            self.current_page.insert_textbox(
                text_rect,
                f'"{text}..."',
                fontsize=7.4,
                fontname="helv",
                color=COLOR_TEXT_MUTED
            )

            self.cur_y += box_h + 8.0

    def draw_ai_explanation(self, text: str):
        """Draws the synthesized AI guidance with clean wrapping."""
        if not text:
            return

        self.check_space(80.0)
        # Split text into paragraphs
        paras = [p.strip() for p in text.split("\n") if p.strip()]
        
        for p in paras:
            # Estimate height: approx 100 characters per line, 12pt per line
            line_count = max(1, len(p) // 95 + 1)
            para_h = line_count * 13.0 + 6.0
            self.check_space(para_h)

            rect = pymupdf.Rect(self.margin_x, self.cur_y, self.margin_x + self.content_w, self.cur_y + para_h)
            
            # Format bullet points nicely
            if p.startswith(("-", "*", "•")):
                self.current_page.insert_textbox(
                    rect,
                    p,
                    fontsize=8.2,
                    fontname="helv",
                    color=COLOR_DARK_NAVY
                )
            elif p.startswith(("#", "1.", "2.", "3.", "4.", "5.", "6.")):
                self.current_page.insert_textbox(
                    rect,
                    p,
                    fontsize=8.8,
                    fontname="helv",
                    color=COLOR_BLUE
                )
            else:
                self.current_page.insert_textbox(
                    rect,
                    p,
                    fontsize=8.2,
                    fontname="helv",
                    color=COLOR_TEXT_MAIN
                )

            self.cur_y += para_h + 3.0

        self.cur_y += 8.0

    def draw_disclaimer_box(self):
        """Draws regulatory disclaimer callout."""
        box_h = 44.0
        self.check_space(box_h + 10.0)

        rect = pymupdf.Rect(self.margin_x, self.cur_y, self.margin_x + self.content_w, self.cur_y + box_h)
        self.current_page.draw_rect(rect, color=COLOR_AMBER, fill=(1.0, 0.98, 0.92), width=1.0)

        # Amber accent left border
        left_bar = pymupdf.Rect(rect.x0, rect.y0, rect.x0 + 4, rect.y1)
        self.current_page.draw_rect(left_bar, color=None, fill=COLOR_AMBER)

        self.current_page.insert_text(
            (rect.x0 + 12, rect.y0 + 14),
            "IMPORTANT REGULATORY & SURVEYOR DISCLAIMER",
            fontsize=7.8,
            fontname="helv",
            color=(0.7, 0.45, 0.0)
        )

        disclaimer_text = (
            "This document provides preliminary, AI-assisted automobile damage assessment and claim settlement projections based "
            "on computer vision instance segmentation and standard Indian motor tariff rules. All calculations, coverage determinations, "
            "and final claim disbursements remain strictly subject to physical survey and approval by the insurer's licensed loss assessor."
        )
        disc_rect = pymupdf.Rect(rect.x0 + 12, rect.y0 + 18, rect.x1 - 10, rect.y1 - 4)
        self.current_page.insert_textbox(
            disc_rect,
            disclaimer_text,
            fontsize=7.0,
            fontname="helv",
            color=COLOR_TEXT_MUTED
        )

        self.cur_y += box_h + 10.0

    def draw_page_footers(self):
        """Draws footer line and page numbering on every page."""
        total_pages = len(self.doc)
        for p_idx, page in enumerate(self.doc, 1):
            footer_y = self.page_h - 28.0

            # Divider line
            page.draw_line(
                pymupdf.Point(self.margin_x, footer_y - 8.0),
                pymupdf.Point(self.page_w - self.margin_x, footer_y - 8.0),
                color=COLOR_BORDER,
                width=0.6
            )

            # Left footer note
            page.insert_text(
                (self.margin_x, footer_y),
                "AI Automobile Damage Detection & Insurance Claim Assistant • Confidential Report",
                fontsize=7.2,
                fontname="helv",
                color=COLOR_TEXT_MUTED
            )

            # Right page number
            pg_str = f"Page {p_idx} of {total_pages}"
            pl = pymupdf.get_text_length(pg_str, fontname="helv", fontsize=7.2)
            page.insert_text(
                (self.page_w - self.margin_x - pl, footer_y),
                pg_str,
                fontsize=7.2,
                fontname="helv",
                color=COLOR_TEXT_MUTED
            )

    def build_bytes(self) -> bytes:
        """Finalizes the document with footers and returns PDF bytes."""
        self.draw_page_footers()
        return self.doc.tobytes()


def generate_claim_report_pdf(
    damage_report: Optional[Dict],
    parsed_schedule: Optional[Dict],
    claim_calculation: Optional[Dict],
    retrieved_chunks: Optional[List[Dict]],
    final_report: Optional[Dict],
    image_meta: Optional[Dict],
    original_image: Optional[Any] = None,
    annotated_image: Optional[Any] = None
) -> bytes:
    """
    Main entry point: generates a comprehensive, publication-quality PDF report
    from all application pipeline data.
    """
    builder = PDFReportGenerator()

    # Preparation
    rep = damage_report or {}
    damages = rep.get("damages", [])
    sched = parsed_schedule or {}
    calc = claim_calculation or {}
    chunks = retrieved_chunks or []
    llm_rep = final_report or {}
    meta = image_meta or {}

    today_str = date.today().isoformat()
    ref_id = f"CLM-{today_str.replace('-', '')}-{meta.get('filename', 'DOC')[:6].upper()}"

    # 1. Header Banner
    builder.draw_top_header(
        title="AUTOMOBILE DAMAGE ASSESSMENT & CLAIM REPORT",
        subtitle="AI Vision (YOLO26m-seg 960x960) • PyMuPDF Schedule Extraction • ChromaDB RAG",
        ref_id=ref_id,
        date_str=today_str
    )

    # 2. Section 1: Overview
    builder.draw_section_heading("1", "Vehicle & Image Analysis Overview")
    overview_items = [
        ("Input Image Filename:", meta.get("filename", "N/A")),
        ("Image Resolution:", meta.get("resolution", "N/A")),
        ("Dataset Source:", meta.get("source", "Car-DD Benchmark Dataset")),
        ("Total Damages Detected:", f"{len(damages)} instances"),
        ("Overall Damage Severity:", rep.get("overall_severity", "none").upper()),
        ("Total Estimated Damage Area:", f"{rep.get('total_affected_area_pct', 0.0)}% of vehicle area"),
    ]
    builder.draw_key_value_grid(overview_items, cols=2)

    # 3. Visual Evidence (Original Image & Annotated Mask)
    orig_bytes = _image_to_bytes(original_image)
    ann_bytes = _image_to_bytes(annotated_image)
    if orig_bytes or ann_bytes:
        builder.draw_evidence_images(orig_bytes, ann_bytes)

    # 4. Section 2: Detected Damages Table
    builder.draw_section_heading("2", "Detected Damage Breakdown")
    if damages:
        headers = ["#", "Damage Type", "Confidence", "Affected Area", "Severity", "Bounding Box [x1, y1, x2, y2]"]
        rows = [
            [
                str(i),
                d.get("type", "").capitalize(),
                f"{d.get('confidence', 0.0):.2f}",
                f"{d.get('area_pct_of_car_estimate', 0.0)}%",
                d.get("severity", "none").upper(),
                f"[{d['bbox'][0]}, {d['bbox'][1]}, {d['bbox'][2]}, {d['bbox'][3]}]" if d.get("bbox") else "-"
            ]
            for i, d in enumerate(damages, 1)
        ]
        ratios = [0.06, 0.22, 0.16, 0.18, 0.16, 0.22]
        builder.draw_table(headers, rows, ratios, align_right_cols=[0, 2, 3])
    else:
        builder.draw_key_value_grid([("Damage Detection Status:", "No damage instances detected above confidence threshold")], cols=1)

    # 5. Section 3: Extracted Policy Schedule Details
    builder.draw_section_heading("3", "Extracted Policy Schedule Facts")
    insurer_name = sched.get("insurer_display") or sched.get("insurer") or "Insurance Provider"
    v_make_model = f"{sched.get('vehicle_make', '')} {sched.get('vehicle_model', '')}".strip() or "MARUTI SUZUKI SWIFT VXI"
    addons_list = sched.get("addons", [])
    addons_str = ", ".join(addons_list) if addons_list else "None listed on schedule"

    policy_items = [
        ("Insurance Provider:", insurer_name),
        ("Policy Number:", sched.get("policy_number") or "N/A"),
        ("Policy Type:", sched.get("policy_type") or "Private Car Package Policy"),
        ("Policyholder Name:", sched.get("insured_name") or "N/A"),
        ("Vehicle Make & Model:", v_make_model),
        ("Registration Plate:", sched.get("registration_number") or "N/A"),
        ("Insured Declared Value (IDV):", f"Rs. {float(sched.get('idv') or 0.0):,.2f}"),
        ("Applicable Deductible:", f"Rs. {float(sched.get('deductible') or 0.0):,.2f}"),
        ("Policy Validity Period:", f"{sched.get('policy_start', 'N/A')} to {sched.get('policy_end', 'N/A')}"),
        ("Active Add-on Covers:", addons_str),
    ]
    builder.draw_key_value_grid(policy_items, cols=2)

    # 6. Section 4: Workshop Repair Estimates & Claim Calculation
    builder.draw_section_heading("4", "Workshop Repair Estimates & Claim Calculation")
    gross = float(calc.get("gross_assessed", 0.0))
    depreciation = float(calc.get("depreciation_total", 0.0))
    deductible = float(calc.get("deductible", 0.0))
    payable = float(calc.get("payable", 0.0))

    # Prominent green settlement card
    builder.draw_claim_hero_card(gross, depreciation, deductible, payable)

    # Itemized lines table
    lines = calc.get("lines", [])
    if lines:
        l_headers = ["Item Description", "Type", "Material", "Amount (Rs)", "Dep %", "Dep Deduction", "Admissible"]
        l_rows = [
            [
                l.get("description") or l.get("kind", "").capitalize(),
                l.get("kind", "").capitalize(),
                l.get("material", "-").capitalize() or "-",
                f"Rs. {l.get('amount', 0.0):,.2f}",
                f"{l.get('dep_rate', 0.0) * 100:.0f}%",
                f"Rs. {l.get('dep_amount', 0.0):,.2f}",
                "YES" if l.get("admissible") else "NO"
            ]
            for l in lines
        ]
        l_ratios = [0.32, 0.12, 0.12, 0.16, 0.09, 0.14, 0.05]
        builder.draw_table(l_headers, l_rows, l_ratios, align_right_cols=[3, 4, 5])

    # 7. Section 5: Retrieved Policy Clauses (RAG Citations)
    if chunks:
        builder.draw_section_heading("5", "Retrieved Policy Conditions (RAG Citations)")
        builder.draw_rag_citations(chunks)

    # 8. Section 6: AI Guidance & Assessment
    ai_text = llm_rep.get("text")
    if ai_text:
        builder.draw_section_heading("6", "AI Guidance & Claim Assessment")
        builder.draw_ai_explanation(ai_text)

    # 9. Section 7: Regulatory Disclaimer
    builder.draw_section_heading("7", "Regulatory Notice & Inspection Requirement")
    builder.draw_disclaimer_box()

    # Finalize & return bytes
    return builder.build_bytes()
