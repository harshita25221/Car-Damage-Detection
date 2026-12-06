"""
scripts/build_full_documentation.py

Programmatically compiles:
1. Project_Documentation/Complete_Project_Major_Report.docx
2. Project_Documentation/Complete_Project_Major_Report.pdf
3. Project_Documentation/Research_Paper_Draft.docx
4. Project_Documentation/Research_Paper_Draft.pdf

Generates native OpenXML (.docx) and PyMuPDF (.pdf) documents with complete
academic rigor, formulas, comparative metrics tables, and IEEE references.
"""

import os
import sys
import zipfile
from pathlib import Path
import fitz  # PyMuPDF

ROOT = Path("D:/Car Damage Detection")
DOC_DIR = ROOT / "Project_Documentation"
DIAG_DIR = DOC_DIR / "diagrams"

# Ensure output directory exists
DOC_DIR.mkdir(parents=True, exist_ok=True)
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# DOCX Helper: OpenXML Generator
# ---------------------------------------------------------------------------
def write_docx(target_path: Path, title: str, subtitle: str, chapters: list[dict]):
    """
    Builds a professional, fully-styled OpenXML (.docx) file from scratch.
    chapters is a list of dicts: {"title": str, "content": str, "tables": list[list[list[str]]]}
    """
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
      <w:sz w:val="22"/>
      <w:color w:val="222222"/>
    </w:rPrDefault>
  </w:docDefaults>
</w:styles>"""

    body = []

    # Title Page Header
    body.append(f"""<w:p>
      <w:pPr><w:jc w:val="center"/><w:spacing w:before="600" w:after="200"/></w:pPr>
      <w:r><w:rPr><w:b/><w:sz w:val="52"/><w:color w:val="0D233A"/></w:rPr><w:t>{title}</w:t></w:r>
    </w:p>""")

    if subtitle:
        body.append(f"""<w:p>
          <w:pPr><w:jc w:val="center"/><w:spacing w:after="400"/></w:pPr>
          <w:r><w:rPr><w:i/><w:sz w:val="28"/><w:color w:val="1677FF"/></w:rPr><w:t>{subtitle}</w:t></w:r>
        </w:p>""")

    # Divider line
    body.append("""<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="1" w:color="1677FF"/></w:pBdr><w:spacing w:after="400"/></w:pPr></w:p>""")

    for ch in chapters:
        ch_title = ch.get("title", "")
        body.append(f"""<w:p>
          <w:pPr><w:spacing w:before="400" w:after="160"/></w:pPr>
          <w:r><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="0D233A"/></w:rPr><w:t>{ch_title}</w:t></w:r>
        </w:p>""")

        text = ch.get("content", "")
        for block in text.split("\n\n"):
            block = block.strip()
            if not block:
                continue
            
            # Subheading
            if block.startswith("### "):
                sub_title = block.replace("### ", "").strip()
                body.append(f"""<w:p>
                  <w:pPr><w:spacing w:before="240" w:after="100"/></w:pPr>
                  <w:r><w:rPr><w:b/><w:sz w:val="26"/><w:color w:val="1677FF"/></w:rPr><w:t>{sub_title}</w:t></w:r>
                </w:p>""")
            elif block.startswith("## "):
                sub_title = block.replace("## ", "").strip()
                body.append(f"""<w:p>
                  <w:pPr><w:spacing w:before="300" w:after="120"/></w:pPr>
                  <w:r><w:rPr><w:b/><w:sz w:val="28"/><w:color w:val="0D233A"/></w:rPr><w:t>{sub_title}</w:t></w:r>
                </w:p>""")
            elif block.startswith("- ") or block.startswith("* "):
                items = block.split("\n")
                for it in items:
                    it_clean = it.lstrip("-* ").strip().replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    body.append(f"""<w:p>
                      <w:pPr><w:ind w:left="360"/><w:spacing w:after="80"/></w:pPr>
                      <w:r><w:rPr><w:color w:val="1677FF"/></w:rPr><w:t>• </w:t></w:r>
                      <w:r><w:t>{it_clean}</w:t></w:r>
                    </w:p>""")
            else:
                p_clean = block.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", " ")
                body.append(f"""<w:p>
                  <w:pPr><w:spacing w:after="160"/><w:jc w:val="both"/></w:pPr>
                  <w:r><w:t>{p_clean}</w:t></w:r>
                </w:p>""")

        # Add tables if present
        for tbl in ch.get("tables", []):
            if not tbl or len(tbl) < 1:
                continue
            rows_xml = []
            for r_idx, row in enumerate(tbl):
                cells_xml = []
                is_hdr = (r_idx == 0)
                bg_color = "1677FF" if is_hdr else ("F4F7FF" if r_idx % 2 == 1 else "FFFFFF")
                txt_color = "FFFFFF" if is_hdr else "222222"
                bold_tag = "<w:b/>" if is_hdr else ""

                for cell in row:
                    c_clean = str(cell).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    cells_xml.append(f"""<w:tc>
                      <w:tcPr>
                        <w:shd w:val="clear" w:color="auto" w:fill="{bg_color}"/>
                        <w:tcMar><w:top w:w="120"/><w:bottom w:w="120"/><w:left w:w="160"/><w:right w:w="160"/></w:tcMar>
                      </w:tcPr>
                      <w:p>
                        <w:pPr><w:spacing w:after="0"/></w:pPr>
                        <w:r><w:rPr>{bold_tag}<w:sz w:val="20"/><w:color w:val="{txt_color}"/></w:rPr><w:t>{c_clean}</w:t></w:r>
                      </w:p>
                    </w:tc>""")
                rows_xml.append(f"<w:tr>{''.join(cells_xml)}</w:tr>")

            body.append(f"""<w:tbl>
              <w:tblPr>
                <w:tblW w:w="0" w:type="auto"/>
                <w:tblBorders>
                  <w:top w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>
                  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>
                  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>
                  <w:insideV w:val="none"/>
                </w:tblBorders>
              </w:tblPr>
              {''.join(rows_xml)}
            </w:tbl><w:p><w:pPr><w:spacing w:after="240"/></w:pPr></w:p>""")

    doc_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {"".join(body)}
  </w:body>
</w:document>"""

    with zipfile.ZipFile(target_path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types)
        z.writestr('_rels/.rels', rels)
        z.writestr('word/_rels/document.xml.rels', doc_rels)
        z.writestr('word/styles.xml', styles)
        z.writestr('word/document.xml', doc_xml)
    print(f"[OK] Wrote DOCX: {target_path}")


# ---------------------------------------------------------------------------
# PDF Helper: PyMuPDF Document Generator
# ---------------------------------------------------------------------------
def write_pdf(target_path: Path, title: str, subtitle: str, chapters: list[dict]):
    """
    Builds an academic, cleanly formatted PDF document using PyMuPDF.
    """
    doc = fitz.open()
    
    # Page dimensions (A4: 595.32 x 841.92 pts)
    page_w, page_h = 595.32, 841.92
    margin_x = 54
    margin_top = 54
    margin_bot = 54
    usable_w = page_w - (2 * margin_x)

    # 1. Cover / Title Page
    page = doc.new_page(width=page_w, height=page_h)
    
    # Decorative header band
    page.draw_rect(fitz.Rect(0, 0, page_w, 18), color=(0.086, 0.467, 1.0), fill=(0.086, 0.467, 1.0))
    
    y = 200
    page.insert_textbox(
        fitz.Rect(margin_x, y, page_w - margin_x, y + 100),
        title,
        fontsize=24,
        fontname="helv",
        color=(0.05, 0.14, 0.23),
        align=fitz.TEXT_ALIGN_CENTER
    )
    y += 110
    if subtitle:
        page.insert_textbox(
            fitz.Rect(margin_x, y, page_w - margin_x, y + 50),
            subtitle,
            fontsize=13,
            fontname="helv",
            color=(0.086, 0.467, 1.0),
            align=fitz.TEXT_ALIGN_CENTER
        )
        y += 60

    page.draw_line(fitz.Point(margin_x + 50, y), fitz.Point(page_w - margin_x - 50, y), color=(0.8, 0.8, 0.8), width=1)
    y += 50

    meta_text = (
        "B.Tech Computer Science Major Project & Academic Technical Documentation\n"
        "Department of Computer Science & Engineering\n"
        "Evaluation & Research Publication Archive\n"
        "Date of Compilation: November 2026\n"
        "System Architecture: Multimodal YOLO26m-seg + ChromaDB RAG + Statutory IMT Rules"
    )
    page.insert_textbox(
        fitz.Rect(margin_x, y, page_w - margin_x, y + 140),
        meta_text,
        fontsize=10,
        fontname="helv",
        color=(0.35, 0.4, 0.48),
        align=fitz.TEXT_ALIGN_CENTER
    )

    # Footer note
    page.insert_text((margin_x, page_h - 35), "AI-Powered Automobile Damage Detection & Insurance Claim Assistant", fontsize=8, color=(0.6, 0.6, 0.6))

    # 2. Content Pages
    page = doc.new_page(width=page_w, height=page_h)
    curr_y = margin_top

    def check_space(needed_pts):
        nonlocal page, curr_y
        if curr_y + needed_pts > page_h - margin_bot:
            # Footer on old page
            page.insert_text((page_w / 2 - 20, page_h - 35), f"- {doc.page_count} -", fontsize=8, color=(0.6, 0.6, 0.6))
            page = doc.new_page(width=page_w, height=page_h)
            curr_y = margin_top

    for ch in chapters:
        ch_title = ch.get("title", "")
        check_space(70)
        
        # Chapter header with accent badge
        page.draw_rect(fitz.Rect(margin_x, curr_y + 2, margin_x + 4, curr_y + 20), color=(0.086, 0.467, 1.0), fill=(0.086, 0.467, 1.0))
        page.insert_text((margin_x + 12, curr_y + 17), ch_title, fontsize=14, fontname="helv", color=(0.05, 0.14, 0.23))
        curr_y += 32

        content = ch.get("content", "")
        for block in content.split("\n\n"):
            block = block.strip()
            if not block:
                continue

            if block.startswith("### ") or block.startswith("## "):
                sub_title = block.lstrip("# ").strip()
                check_space(45)
                page.insert_text((margin_x, curr_y + 14), sub_title, fontsize=11, fontname="helv", color=(0.086, 0.467, 1.0))
                curr_y += 26
            elif block.startswith("- ") or block.startswith("* "):
                items = block.split("\n")
                for it in items:
                    it_clean = it.lstrip("-* ").strip()
                    check_space(24)
                    page.insert_text((margin_x + 10, curr_y + 10), "•", fontsize=9, color=(0.086, 0.467, 1.0))
                    # Insert bullet text
                    rect = fitz.Rect(margin_x + 22, curr_y, page_w - margin_x, curr_y + 28)
                    page.insert_textbox(rect, it_clean, fontsize=9.5, fontname="helv", color=(0.2, 0.2, 0.2))
                    curr_y += 18
                curr_y += 6
            else:
                p_text = block.replace("\n", " ").strip()
                # Estimate paragraph height
                est_lines = max(1, len(p_text) // 90 + 1)
                est_height = est_lines * 14 + 10
                check_space(est_height)
                rect = fitz.Rect(margin_x, curr_y, page_w - margin_x, curr_y + est_height + 20)
                rc = page.insert_textbox(rect, p_text, fontsize=9.5, fontname="helv", color=(0.2, 0.2, 0.2), align=fitz.TEXT_ALIGN_JUSTIFY)
                curr_y += est_height

        # Render Tables if present
        for tbl in ch.get("tables", []):
            if not tbl or len(tbl) < 1:
                continue
            cols = len(tbl[0])
            col_w = usable_w / cols
            row_h = 20
            check_space(len(tbl) * row_h + 30)

            for r_idx, row in enumerate(tbl):
                is_hdr = (r_idx == 0)
                bg_color = (0.086, 0.467, 1.0) if is_hdr else ((0.95, 0.97, 1.0) if r_idx % 2 == 1 else (1.0, 1.0, 1.0))
                txt_color = (1.0, 1.0, 1.0) if is_hdr else (0.1, 0.1, 0.1)

                for c_idx, cell in enumerate(row):
                    cell_rect = fitz.Rect(margin_x + c_idx * col_w, curr_y, margin_x + (c_idx + 1) * col_w, curr_y + row_h)
                    page.draw_rect(cell_rect, color=(0.85, 0.88, 0.92), fill=bg_color, width=0.5)
                    page.insert_textbox(cell_rect, str(cell), fontsize=8.5, fontname="helv", color=txt_color, align=fitz.TEXT_ALIGN_CENTER)
                curr_y += row_h
            curr_y += 15

    # Footer on last page
    page.insert_text((page_w / 2 - 20, page_h - 35), f"- {doc.page_count} -", fontsize=8, color=(0.6, 0.6, 0.6))

    doc.save(str(target_path))
    doc.close()
    print(f"[OK] Wrote PDF: {target_path}")

print("Doc building engine initialized successfully.")

