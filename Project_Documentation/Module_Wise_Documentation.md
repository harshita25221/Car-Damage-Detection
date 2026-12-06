# Module-Wise Technical Documentation
**Project:** AI-Powered Automobile Damage Detection and Insurance Claim Assistant  
**Document Scope:** Detailed Codebase Engineering Specifications  
**Date:** November 4, 2026  

---

## 1. Module Overview

The application comprises five primary engineering subsystems organized into modular Python packages:
1. **`vision/`**: Computer vision, neural network inference, instance segmentation, and quantitative severity estimation.
2. **`documents/`**: PDF text parsing, regex schedule field extraction, and RapidFuzz policy verification.
3. **`rag/`**: Document ingestion, chunking, BGE vector embeddings, ChromaDB indexing, and semantic search.
4. **`llm/`**: Statutory Indian Motor Tariff deterministic calculation, prompt engineering, and Groq LLM orchestration.
5. **`ui/`**: 10-step wizard navigation, dark navy styling, floating conversational chatbot, and ReportLab PDF reporting.

---

## 2. Module 1: `vision/` (Computer Vision Subsystem)

### 2.1 `vision/detector.py`
* **Purpose:** Core computer vision inference controller. Loads fine-tuned YOLO instance segmentation models, executes forward passes, processes non-maximum suppression (NMS), and standardizes output detections.
* **Key Functions:**
  - `detect(image_path_or_array, conf_threshold=0.25) -> tuple[dict, np.ndarray]`: Main entry point. Loads the image, handles color space conversions (BGR to RGB), calls Ultralytics prediction, extracts masks and bounding boxes, and invokes severity calculation.
  - `_extract_damages(result, original_shape) -> list[dict]`: Parses raw Ultralytics `Results` object. Extracts polygon coordinates from `result.masks.xy`, computes bounding boxes in `[x1, y1, x2, y2]` format, and matches class IDs against `config/classes.py`.
* **Selected Model Checkpoint:** `models/best_cardd_yolo26m_960_seg.pt` (YOLO26m-seg at $960 \times 960$ resolution).
* **Output Data Contract:**
  ```python
  {
      "damages": [
          {
              "class_id": int,
              "type": str,               # 'dent', 'scratch', 'crack', 'glass shatter', 'lamp broken', 'tire flat'
              "confidence": float,       # 0.0 to 1.0
              "bbox": [float, float, float, float],
              "area_pixels": int,
              "area_pct_of_car_estimate": float,
              "severity": str            # 'low', 'moderate', 'high'
          }
      ],
      "total_affected_area_pct": float,
      "overall_severity": str,           # 'low', 'moderate', 'high'
      "car_area_is_estimate": bool
  }
  ```

### 2.2 `vision/severity.py`
* **Purpose:** Translates raw geometric pixel counts into standardized insurance damage severity ratings.
* **Algorithms & Formulas:**
  - **Car Hull Estimation:** When an external car mask is absent, applies Otsu adaptive thresholding and morphological closing (`cv2.morphologyEx`) to estimate the vehicle's visible profile silhouette in pixel units:
    $$\text{Vehicle Pixel Area} = \sum_{(x,y)} \mathbb{I}(\text{Otsu Mask}(x,y) > 0)$$
  - **Percentage Affected Area:**
    $$\text{Area \%} = \frac{\sum \text{Damage Mask Pixels}}{\text{Estimated Vehicle Area}} \times 100$$
  - **Threshold Matrix (`AREA_THRESHOLDS`):**
    - `scratch`: Low $< 1.0\%$, Moderate $1.0\% \text{ to } 4.0\%$, High $> 4.0\%$
    - `dent`: Low $< 2.0\%$, Moderate $2.0\% \text{ to } 6.0\%$, High $> 6.0\%$
    - `crack`: Low $< 0.8\%$, Moderate $0.8\% \text{ to } 3.0\%$, High $> 3.0\%$
    - `glass shatter`, `lamp broken`, `tire flat`: Automatically classified as **High** severity due to mandatory part replacement under Indian Motor Tariff guidelines.

### 2.3 `vision/visualize.py`
* **Purpose:** Generates visual overlays displaying segmented damage contours and metadata badges.
* **Implementation:** Uses OpenCV `cv2.fillPoly` on a blank transparency mask, blending it onto the vehicle photograph via `cv2.addWeighted(src1, 0.65, overlay, 0.35, 0)` to achieve a translucent neon effect without obscuring underlying surface features.

---

## 3. Module 2: `documents/` (Policy Intelligence Subsystem)

### 3.1 `documents/parser.py` & `documents/extract.py`
* **Purpose:** Extracts structured fields from unstructured insurance policy schedule PDFs.
* **Key Regex Patterns:**
  - **Policy Number:** `r"(?:Policy\s*(?:No|Number)\s*[:.-]?\s*)([A-Z0-9\-\/]{10,35})"`
  - **Insured Declared Value (IDV):** `r"(?:Total\s*IDV|IDV|Insured\s*Declared\s*Value)\s*[:.-]?\s*(?:Rs\.?|INR)?\s*([\d,]+(?:\.\d+)?)"`
  - **Compulsory Deductible:** `r"(?:Compulsory\s*Deductible|Policy\s*Excess)\s*[:.-]?\s*(?:Rs\.?|INR)?\s*([\d,]+(?:\.\d+)?)"`
  - **Add-on Covers:** Detects endorsements such as `Depreciation Shield`, `Consumable Expenses`, `Engine Protector`, `Roadside Assistance`, `Key Replacement`.

### 3.2 `documents/verify.py`
* **Purpose:** Cross-validates claimant FNOL declarations against parsed policy certificate facts to identify fraud, policy mismatches, or lapse in coverage.
* **Mathematical Similarity:** Uses Levenshtein-based fuzzy ratio scoring via **RapidFuzz**:
  $$\text{Score} = \text{fuzz.token\_set\_ratio}(\text{Declared Text}, \text{Certificate Text})$$
* **Validation Criteria:**
  - Policyholder Name score $\ge 70\%$
  - Vehicle Model score $\ge 65\%$
  - Registration Number normalized exact match
  - Validity check: $\text{Policy Start} \le \text{Accident Date} \le \text{Policy End}$

---

## 4. Module 3: `rag/` (Retrieval-Augmented Generation Subsystem)

### 4.1 `rag/ingest.py`
* **Purpose:** Indexes multi-page policy contracts into ChromaDB.
* **Corpus Scope:** 5 licensed Indian motor insurers listed in `data/manifest.csv`:
  1. Bajaj General Insurance (formerly Bajaj Allianz) — UIN: `IRDAN113RP0025V01200102`
  2. Tata AIG General Insurance — UIN: `IRDAN108RP0002V01200001`
  3. Shriram General Insurance — UIN: `IRDAN137RP0016V01200809`
  4. ICICI Lombard General Insurance — UIN: `IRDAN115RP0017V01200102`
  5. IFFCO-Tokio General Insurance — UIN: `IRDAN106P0015V01200102`
* **Chunking Strategy:** Section-aware chunking splitting text into $500$-word segments with $80$-word overlap, preserving chapter headers, page offsets, and cover tags.
* **Vector Model:** `BAAI/bge-small-en` (384 embedding dimensions, normalized $L_2$ metric).

### 4.2 `rag/retrieve.py`
* **Purpose:** Executes semantic vector retrieval for relevant insurance clauses.
* **Insurer Scoping:** Strictly restricts retrieval to the claimant's verified insurer:
  ```python
  collection.query(
      query_texts=[query_str],
      n_results=max_chunks,
      where={"insurer": insurer_key}
  )
  ```
  This eliminates cross-insurer clause bleeding (e.g., retrieving a Tata AIG exclusion for a Bajaj Allianz policy).

---

## 5. Module 4: `llm/` (Financial Calculation & Cognitive Subsystem)

### 5.1 `llm/rules.py` (Deterministic Claim Engine)
* **Purpose:** Implements statutory **Indian Motor Tariff (IMT) Section 1** arithmetic.
* **Key Functions:**
  - `compute_claim(items, age_months, deductible, idv, addons) -> dict`:
    1. Evaluates each repair line item based on material type (`plastic`, `rubber`, `nylon`, `glass`, `fiber`, `metal`, `paint`, `labour`).
    2. Inspects `addons`: If `Depreciation Shield` / `Zero Depreciation` is active, waives part depreciation to $0.0\%$.
    3. Calculates paint depreciation: $50\%$ on material component.
    4. Computes:
       $$\text{Net Assessed Loss} = \text{Gross Estimate} - \text{Total Depreciation}$$
       $$\text{Estimated Net Payable} = \max(0.0, \min(\text{Net Assessed Loss} - \text{Compulsory Excess}, \text{IDV}))$$
    5. Returns an immutable, auditable dictionary containing full line-item math and applied policy notes.

### 5.2 `llm/report.py` & `llm/prompts.py`
* **Purpose:** Ingests deterministic calculation results and RAG chunks to produce an explanatory report via Groq.
* **Hallucination Guardrail (`unexplained_amounts`):** Scans the LLM output text using regex for any currency amounts ($\text{Rs } X, ₹ X$) that did not originate from the deterministic calculation ledger or retrieved policy source chunks. Flags violations with an explicit audit warning.

---

## 6. Module 5: `ui/` (Presentation & Interactive Surveyor Chatbot)

### 6.1 `ui/surveyor_chat.py`
* **Purpose:** Floating conversational AI Insurance Surveyor mounted on Step 9.
* **Key Components:**
  - `gather_surveyor_context()`: Assembles claimant FNOL, schedule facts, YOLO damages, workshop items, IMT math, and RAG clauses.
  - `format_surveyor_markdown()`: Uses `markdown_it` with table extension (`MarkdownIt().enable("table")`) to convert Markdown comparison tables into responsive HTML tables wrapped in `<div class="surveyor-table-wrap">`.
  - Floating launcher button styled with fixed positioning (`bottom: 28px; right: 28px; z-index: 999999`).
  - Expandable modal overlay with chat history, suggested questions, and clear-chat confirmation dialog.

### 6.2 `ui/pdf_report.py`
* **Purpose:** Generates a downloadable, multi-page survey assessment PDF using **ReportLab**.
* **Sections:** Document Header, Incident Metadata, Detected Damages Table, Workshop Estimate Breakdown, IMT Depreciation & Settlement Ledger, RAG Policy Citations, and Surveyor Legal Disclaimers.

