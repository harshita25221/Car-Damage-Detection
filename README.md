# AI-Powered Automobile Damage Detection & Insurance Claim Assistant

An end-to-end multimodal web application combining **YOLO26m-seg instance segmentation (960×960)**, **insurer-scoped ChromaDB Retrieval-Augmented Generation (RAG)**, **deterministic Indian Motor Tariff (IMT) claim estimation**, and an **AI Insurance Surveyor Assistant** built with Streamlit.
Demo Link: https://car-damage-detection-4mpqt5erxoappbg5rjdvlmz.streamlit.app/
---

## Key Capabilities

1. **Claim Intimation & Policy Schedule Parsing (`documents/schedule_parser.py`)**
   - Local PyMuPDF extraction of policy number, insured name, vehicle details, registration date, IDV, deductibles, and add-on endorsements (`Zero / Nil Depreciation`, `Consumable Expenses`, `Engine Protector`, etc.).
   - Cross-verification against First Notice of Loss (FNOL) inputs (`documents/verify.py`).
2. **Automobile Damage Detection & Segmentation (`vision/detector.py`, `vision/severity.py`)**
   - Runs `models/best_cardd_yolo26m_960_seg.pt` (`YOLO26m-seg` at `960×960`) across 6 CarDD damage categories: `dent`, `scratch`, `crack`, `glass shatter`, `lamp broken`, and `tire flat`.
   - Computes pixel-level mask overlays and surface-area-ratio severity classifications (`low`, `moderate`, `high`).
3. **Insurer-Scoped Policy Clause Retrieval (`rag/retrieve.py`, `rag/ingest.py`)**
   - Semantic retrieval over pre-indexed policy wordings in ChromaDB (`vectorstore/`) using `BAAI/bge-small-en-v1.5`, filtered strictly by insurer metadata (`bajaj_general`, `tata_aig`, `icici_lombard`, `shriram_general`, `iffco_tokio`).
4. **Deterministic Claim Calculation & AI Surveyor Assistant (`llm/rules.py`, `llm/report.py`, `ui/surveyor_chat.py`)**
   - Applies Indian Motor Tariff (IMT) Section 1 depreciation schedules and deductibles deterministically in Python.
   - Generates grounded explanations via Groq (`GROQ_API_KEY`) with automatic rule-based fallback, interactive floating surveyor chat, and multi-page PDF export (`ui/pdf_report.py`).

---

## Project Structure

```text
├── app.py                     # Main Streamlit multi-step application entrypoint
├── requirements.txt           # Python dependencies
├── packages.txt               # System packages for Streamlit Cloud (libgl1, libglib2.0-0)
├── .streamlit/
│   ├── config.toml            # Dark theme & server settings
│   └── secrets.toml.example   # Template for Streamlit Cloud Secrets
├── config/                    # Model & severity threshold settings
├── data/                      # Policy PDFs, manifest.csv, and sample test images
├── documents/                 # Schedule PDF parser and FNOL verification
├── llm/                       # Deterministic IMT rules, prompts, and Groq/fallback report builder
├── models/                    # Trained YOLO26m-seg weights (best_cardd_yolo26m_960_seg.pt)
├── rag/                       # PDF chunking, BGE embeddings, ChromaDB ingestion & retrieval
├── ui/                        # Streamlit pages, state management, PDF report, surveyor chatbot
├── vectorstore/               # Pre-indexed ChromaDB policy library
├── scripts/                   # Training, RFS sampling, evaluation curve & doc generators
└── tests/                     # Pytest suite (detector, rules, schedule parser, integration)
```

---

## Running Locally

```bash
pip install -r requirements.txt
# Optional: create .env with GROQ_API_KEY=your_key_here
streamlit run app.py
```

---

## Deploying to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select repository `harshita25221/Car-Damage-Detection`, branch `main` (or `master`), and main file path `app.py`.
4. Open **Advanced settings → Secrets** and add your Groq API key (optional; deterministic template/fallback mode works even without it):
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
5. Click **Deploy**. Streamlit Cloud will automatically install `packages.txt`, `requirements.txt`, load the pre-indexed `vectorstore/` and `models/best_cardd_yolo26m_960_seg.pt`, and launch `app.py`.
