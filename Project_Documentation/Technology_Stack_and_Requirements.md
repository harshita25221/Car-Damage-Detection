# Technology Stack & Environment Requirements
**Project:** AI-Powered Automobile Damage Detection and Insurance Claim Assistant  
**Audience:** System Administrators, DevOps Engineers & Academic Examiners  
**Date:** November 4, 2026  

---

## 1. Complete Technology Inventory

Every technology listed below has been verified as actively imported and executed within the project codebase.

| Category | Technology / Library | Verified Version | Module Usage | Architectural Purpose & Justification |
| :--- | :--- | :---: | :--- | :--- |
| **Core Language** | **Python** | `3.13.3` (64-bit) | Global (`.py`) | Core programming language for deep learning inference, data processing, and web serving. |
| **Deep Learning** | **PyTorch** | `2.11.0+cu130` / `2.6.0` | `vision/`, `scripts/` | Neural network computation backend, tensor operations, GPU acceleration, and autograd execution. |
| **Vision Framework** | **Ultralytics YOLO** | `8.4.190` | `vision/detector.py`, `scripts/03_train.py` | State-of-the-art instance segmentation framework managing YOLO26/YOLO11 architecture definitions, NMS, and weights loading. |
| **Image Processing** | **OpenCV (cv2)** | `4.10.0` | `vision/visualize.py`, `vision/severity.py` | Image I/O, color space transformation (BGR/RGB), polyfill mask drawing, and alpha-blended rendering. |
| **Array Computing** | **NumPy** | `2.1.3` | `vision/`, `rag/`, `llm/` | High-performance multidimensional array manipulations, boolean mask slicing, and numerical metrics. |
| **Frontend Framework** | **Streamlit** | `1.42.0` | `app.py`, `ui/pages/`, `ui/navigation.py` | Reactive web dashboard framework powering the 10-step wizard interface, state management, and file uploaders. |
| **Vector Database** | **ChromaDB** | `0.6.3` | `rag/ingest.py`, `rag/retrieve.py` | High-performance, open-source embedded vector database with persistent SQLite storage for policy chunk retrieval. |
| **Embeddings** | **Sentence-Transformers** | `3.4.1` | `rag/ingest.py`, `rag/retrieve.py` | Generates 384-dimensional dense semantic vector representations using model `BAAI/bge-small-en`. |
| **LLM Inference** | **Groq SDK** | `1.7.0` | `llm/report.py`, `ui/surveyor_chat.py` | Cloud API client for Groq LPUs, providing sub-second inference using model `openai/gpt-oss-120b`. |
| **Markdown Parser** | **markdown-it-py** | `3.0.0` | `ui/surveyor_chat.py` | CommonMark and GitHub Flavored Markdown (GFM) parser with table support for formatting chatbot responses. |
| **Fuzzy Matching** | **RapidFuzz** | `3.12.2` | `documents/verify.py` | Fast C++ based Levenshtein and token-set distance algorithms for cross-validating claimant details with policy records. |
| **PDF Extraction** | **PyMuPDF (fitz) / pdfplumber** | `1.25.3` | `documents/parser.py`, `rag/ingest.py` | Robust PDF document text extraction, font parsing, and multi-page layout processing. |
| **Report Generation** | **ReportLab** | `4.3.1` | `ui/pdf_report.py`, `p10_export_report.py` | Programmatic PDF layout engine generating official multi-page survey assessment reports with tables and visual figures. |
| **Testing Suite** | **pytest** | `9.2.0` | `tests/` | Automated unit, regression, and integration testing framework. |
| **Environment Mgmt** | **python-dotenv** | `1.0.1` | `llm/report.py`, `app.py` | Loads environment configurations and API keys from `.env` securely without hardcoding credentials. |

---

## 2. Hardware and Infrastructure Specifications

### 2.1 Training Environment (Model Development)
* **Compute:** NVIDIA L4 Tensor Core GPU (24 GB GDDR6 VRAM)
* **Host Platform:** Google Colab Pro / Linux Compute Instance
* **Storage:** High-throughput NVMe SSD storage for CarDD image/annotation access
* **System RAM:** 32 GB System Memory

### 2.2 Inference & Deployment Environment (Production Application)
* **Processor (CPU):** Intel Core i7 / AMD Ryzen 7 (4 physical cores minimum; 8 threads recommended)
* **GPU (Optional):** NVIDIA RTX 3060 or higher (enables $< 45\text{ms}$ YOLO inference); fallback to CPU execution ($~250\text{ms}$ latency) is fully supported.
* **System RAM:** 16 GB DDR4/DDR5 recommended (minimum 8 GB required for simultaneous Streamlit, YOLO weights, and ChromaDB vector cache).
* **Storage Requirement:** 5 GB available disk space (includes model weights, policy database, and virtual environment).
* **Network Connectivity:** Required for Groq cloud LPU inference; offline fallback mode requires zero internet access.

---

## 3. Environment Setup & Reproduction Instructions

To reproduce the project environment from scratch on a clean machine:

```powershell
# 1. Clone repository and navigate to root directory
cd "d:\Car Damage Detection"

# 2. Create isolated Python 3.13 virtual environment
python -m venv newvenv

# 3. Activate virtual environment
.\newvenv\Scripts\Activate.ps1

# 4. Install production dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 5. Configure environment variables in .env
# Create .env and define:
# GROQ_API_KEY=your_groq_api_key_here
# GROQ_MODEL=openai/gpt-oss-120b

# 6. Execute automated verification test suite
pytest tests/test_rules.py tests/test_schedule_parser.py

# 7. Launch application dashboard
streamlit run app.py
```

