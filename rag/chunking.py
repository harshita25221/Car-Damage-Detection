"""
rag/chunking.py

Turns one policy PDF into a list of text chunks with metadata.

Why not just cut the text every N characters?
  * Policy PDFs repeat a header/footer on every page (noise for search).
  * Several wordings are two-column, so plain text extraction interleaves
    the columns and scrambles sentences.
  * Tables (depreciation rates, add-on lists) must stay in one piece.
  * Each chunk should know which section / add-on cover it belongs to.
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import pymupdf  # PyMuPDF

TARGET_CHARS = 1100   # aim for roughly 250-300 tokens per chunk
MAX_CHARS = 1600      # hard ceiling for one chunk

COVER_UIN_RE = re.compile(r"(?:UIN:\s*)?(IRDAN\w+/A\w+)")


@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict


@dataclass
class _Block:
    kind: str          # "text" or "table"
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    page: int


LIBRARY_ROW_RE = re.compile(r"\|\s*([^|\n]+?)\s*\|\s*(IRDAN\w+/A\w+)\s*$", re.M)


def _library_names(pages: list[list[_Block]]) -> dict:
    """Add-on PDFs start with a table: cover name | cover UIN.
    Use it to name every cover exactly instead of guessing from headings."""
    names = {}
    for blocks in pages[:3]:
        for b in blocks:
            if b.kind == "table":
                for name, uin in LIBRARY_ROW_RE.findall(b.text):
                    names[uin] = re.sub(r"\s+", " ", name).strip()
    return names


def _clean(text: str) -> str:
    """Normalise PDF text: ligatures (the 'ﬁ' in 'ﬁbre' -> 'fi'), odd spaces, and
    dot leaders ('Exceeding 10 years.........50%' -> 'Exceeding 10 years - 50%')."""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[.…·]{4,}", " - ", text)


# ----------------------------------------------------------- page reading
def _norm_key(text: str) -> str:
    """Normalised text used to spot headers/footers that repeat on pages."""
    return re.sub(r"\s+", " ", re.sub(r"\d+", "#", text.lower())).strip()


def _table_to_text(rows: list) -> str:
    """Rows of cells -> 'a | b | c' lines. Empty rows and columns are dropped
    (the table finder often adds padding columns for merged cells)."""
    grid = [[re.sub(r"\s+", " ", _clean(c or "")).strip() for c in row] for row in rows]
    grid = [r for r in grid if any(r)]
    if not grid:
        return ""
    width = max(len(r) for r in grid)
    grid = [r + [""] * (width - len(r)) for r in grid]
    keep = [j for j in range(width) if any(r[j] for r in grid)]
    return "\n".join(" | ".join(r[j] for j in keep) for r in grid)


def _table_rows(page, table) -> list:
    """Cell text read cell-by-cell from the page, so word spaces survive.
    (table.extract() drops the spaces on some of these PDFs.)"""
    rows = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            if cell is None:
                cells.append("")
            else:
                cells.append(page.get_text("text", clip=pymupdf.Rect(cell)))
        rows.append(cells)
    return rows


def _read_page_blocks(page, page_no: int) -> list[_Block]:
    blocks: list[_Block] = []
    table_boxes = []

    try:
        for t in page.find_tables().tables:
            if t.col_count < 2:            # a single column is a layout box, not a table
                continue
            txt = _table_to_text(_table_rows(page, t))
            if txt.count("\n") >= 1 and " | " in txt:   # needs >= 2 rows and >= 2 columns
                x0, y0, x1, y1 = t.bbox
                blocks.append(_Block("table", txt, x0, y0, x1, y1, page_no))
                table_boxes.append((x0, y0, x1, y1))
    except Exception:
        pass  # table detection is a bonus; fall back to plain text

    for b in page.get_text("blocks"):
        x0, y0, x1, y1, text, _, btype = b[:7]
        if btype != 0:
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(a <= cx <= c and bb <= cy <= d for a, bb, c, d in table_boxes):
            continue  # already captured inside a table
        text = re.sub(r"[ \t]+", " ", _clean(text)).strip()
        if len(text) >= 3:
            blocks.append(_Block("text", text, x0, y0, x1, y1, page_no))
    return _reading_order(blocks, page.rect.width)


def _reading_order(blocks: list[_Block], width: float) -> list[_Block]:
    """Top-to-bottom, but left column before right column on 2-column pages."""
    if not blocks:
        return blocks
    narrow = [b for b in blocks if (b.x1 - b.x0) < 0.55 * width]
    left = [b for b in narrow if b.x1 <= 0.55 * width]
    right = [b for b in narrow if b.x0 >= 0.45 * width]
    if len(left) >= 3 and len(right) >= 3:  # two-column page
        mid = width / 2
        full = [b for b in blocks if (b.x1 - b.x0) >= 0.6 * width]
        rest = [b for b in blocks if b not in full]
        col_top = min(b.y0 for b in rest) if rest else 0
        top_full = [b for b in full if b.y0 <= col_top + 5]
        other_full = [b for b in full if b not in top_full]
        L = sorted([b for b in rest if (b.x0 + b.x1) / 2 < mid], key=lambda b: b.y0)
        R = sorted([b for b in rest if (b.x0 + b.x1) / 2 >= mid], key=lambda b: b.y0)
        return (sorted(top_full, key=lambda b: b.y0) + L + R
                + sorted(other_full, key=lambda b: b.y0))
    return sorted(blocks, key=lambda b: (round(b.y0), b.x0))


# ------------------------------------------------------------- cleaning
def _find_boilerplate(pages: list[list[_Block]]) -> set[str]:
    """Short blocks that repeat on many pages (headers, footers, page numbers)."""
    pages_with = defaultdict(set)
    for i, blocks in enumerate(pages):
        for b in blocks:
            if b.kind == "text" and len(b.text) < 450:
                pages_with[_norm_key(b.text)].add(i)
    threshold = max(3, int(0.5 * len(pages)))
    return {k for k, v in pages_with.items() if len(v) >= threshold}


def _is_low_value_page(blocks: list[_Block]) -> bool:
    """Ombudsman address lists are long, repetitive and useless for damage claims."""
    joined = " ".join(b.text for b in blocks)
    return joined.lower().count("ombudsman") >= 5


# ------------------------------------------------------------- headings
def _heading_lines(text: str) -> tuple[str, str]:
    """Split a block into (heading, body). Heading = leading ALL-CAPS lines."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    head: list[str] = []
    for line in lines[:3]:
        letters = [c for c in line if c.isalpha()]
        if (len(letters) >= 4 and len(line) <= 120
                and sum(c.isupper() for c in letters) / len(letters) >= 0.8
                and not line.endswith((".", ","))):
            head.append(line)
        else:
            break
    body = lines[len(head):]
    return " ".join(head), "\n".join(body)


# --------------------------------------------------------------- splitting
def _split_long(text: str) -> list[str]:
    """Split an over-long paragraph on sentence ends."""
    if len(text) <= MAX_CHARS:
        return [text]
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.;:])\s+", text):
        if cur and len(cur) + len(sent) > TARGET_CHARS:
            parts.append(cur.strip())
            cur = ""
        cur += sent + " "
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _split_table(text: str) -> list[str]:
    """Keep the header row on every piece when a table must be split."""
    if len(text) <= MAX_CHARS:
        return [text]
    rows = text.split("\n")
    header, out, cur = rows[0], [], []
    size = len(header)
    for row in rows[1:]:
        if size + len(row) > TARGET_CHARS and cur:
            out.append("\n".join([header] + cur))
            cur, size = [], len(header)
        cur.append(row)
        size += len(row) + 1
    if cur:
        out.append("\n".join([header] + cur))
    return out


# --------------------------------------------------------------- main API
def chunk_pdf(pdf_path: str | Path, base_meta: dict) -> list[Chunk]:
    """
    base_meta comes from data/manifest.csv and must contain at least:
    insurer, insurer_display, doc_type, uin, file.
    """
    pdf_path = Path(pdf_path)
    doc = pymupdf.open(pdf_path)
    pages = [_read_page_blocks(doc[i], i + 1) for i in range(len(doc))]
    boiler = _find_boilerplate(pages)
    cover_names = _library_names(pages)
    name_to_uin = {re.sub(r"[^a-z0-9]", "", n.lower()): u for u, n in cover_names.items()}

    stem = f'{base_meta["insurer"]}-{base_meta["doc_type"]}'
    label = f'{base_meta["insurer_display"]} | {base_meta["doc_type"]}'

    chunks: list[Chunk] = []
    state = {"section": "", "cover": "", "cover_uin": ""}
    buf: list[tuple[str, int]] = []     # (text, page)
    buf_kind = "text"
    prev_line = ""                      # last text line seen (add-on cover title)

    def flush():
        nonlocal buf
        if not buf:
            return
        body = "\n".join(t for t, _ in buf).strip()
        if body:
            where = state["cover"] or state["section"]
            head = f"[{label}" + (f" | {where}" if where else "") + "]"
            meta = {
                **base_meta,
                "section": state["section"],
                "cover": state["cover"],
                "cover_uin": state["cover_uin"],
                "kind": buf_kind,
                "page_start": buf[0][1],
                "page_end": buf[-1][1],
            }
            chunks.append(Chunk(
                id=f"{stem}-{len(chunks):04d}",
                text=f"{head}\n{body}",
                metadata=meta,
            ))
        buf = []

    def add(text: str, page: int, kind: str):
        nonlocal buf_kind
        size = sum(len(t) for t, _ in buf)
        if buf and (kind != buf_kind or size + len(text) > TARGET_CHARS):
            flush()
        buf_kind = kind
        buf.append((text, page))

    for page_blocks in pages:
        if _is_low_value_page(page_blocks):
            continue
        for b in page_blocks:
            if b.kind == "text" and _norm_key(b.text) in boiler:
                continue

            if b.kind == "table":
                flush()
                for piece in _split_table(b.text):
                    add(piece, b.page, "table")
                    flush()
                continue

            # add-on library: a new cover starts at "UIN: IRDAN.../A...."
            m = COVER_UIN_RE.search(b.text)
            if m:
                flush()
                uin = m.group(1)
                title = cover_names.get(uin, "")
                if not title:  # fallback: nearest line above the UIN line
                    lines = [l.strip() for l in b.text.split("\n") if l.strip()]
                    first = lines[0] if lines else ""
                    title = first if first and not first.startswith("UIN") else prev_line
                state["cover"] = title
                state["cover_uin"] = uin
                state["section"] = title

            heading, body = _heading_lines(b.text)
            if heading and not m:
                flush()
                state["section"] = heading
                # a few covers have a title but no "UIN: .../A..." line:
                # recognise them by matching the title to the library table
                key = re.sub(r"[^a-z0-9]", "", heading.lower())
                if key in name_to_uin:
                    state["cover"] = cover_names[name_to_uin[key]]
                    state["cover_uin"] = name_to_uin[key]
                text = body
            else:
                text = b.text
            if text:
                prev_line = text.split("\n")[-1].strip()
                for piece in _split_long(text):
                    add(piece, b.page, "text")
    flush()
    return chunks