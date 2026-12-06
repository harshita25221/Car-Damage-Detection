# System Architecture & Technical Specifications
**Project:** AI-Powered Automobile Damage Detection and Insurance Claim Assistant  
**Target Audience:** Software Architects, External Evaluators & Research Developers  
**Architecture Classification:** Hybrid Multimodal Vision-Language & Deterministic Expert System  
**Date:** November 4, 2026  

---

## 1. High-Level Architectural Philosophy

The system is architected around a strict principle:  
**"Computer Vision for Quantitative Perception, Symbolic Rules for Statutory Calculation, and Generative LLMs for Grounded Synthesis & Dialogue."**

Many contemporary AI prototypes make the fatal mistake of allowing Large Language Models to calculate financial figures or perform pixel segmentation. In this production-ready architecture:
1. **Perception is delegated to YOLO26m-seg:** Deep convolutional and self-attention layers extract precise pixel masks and compute physical area percentages.
2. **Contract understanding is grounded via ChromaDB RAG:** Insurer policy wording clauses are retrieved using dense semantic embeddings with strict insurer-level scoping, preventing cross-insurer clause leakage.
3. **Financial computation is 100% deterministic:** Indian Motor Tariff (IMT) statutory depreciation schedules, zero-depreciation endorsements, and compulsory excess formulas are codified in pure Python (`llm/rules.py`).
4. **Synthesis and Dialogue are handled by Groq LPUs:** The LLM translates structured findings into customer-friendly explanations and answers claimant queries without altering the financial ledger.

---

## 2. Global Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer ["1. Client & Presentation Layer (Streamlit UI)"]
        UI["Streamlit Single-Page App (app.py)"]
        WIZ["10-Step Sequential Stepper (navigation.py)"]
        CHAT["Floating AI Surveyor Assistant (surveyor_chat.py)"]
        CSS["Custom Dark Theme & Style System (styles.py)"]
    end

    subgraph PerceptionLayer ["2. Computer Vision Subsystem (vision/)"]
        IMG_IN["Vehicle Accident Image"]
        PRE["Image Normalization & Validation"]
        YOLO["YOLO26m-seg @ 960x960 (best_cardd_yolo26m_960_seg.pt)"]
        POST["Mask Extraction & Area Estimator (severity.py)"]
        OVERLAY["Neon Alpha-Blended Visualizer (visualize.py)"]
    end

    subgraph DocumentLayer ["3. Document Intelligence Subsystem (documents/)"]
        PDF_IN["Insurance Policy Schedule PDF"]
        PARSER["PyMuPDF / pdfplumber Text Extractor (parser.py)"]
        REGEX["Schedule Key Fact Extractor (extract.py)"]
        FUZZ["RapidFuzz FNOL Cross-Validator (verify.py)"]
    end

    subgraph KnowledgeLayer ["4. RAG Vector Knowledge Subsystem (rag/)"]
        WORDING["IRDAI Policy Contracts & Add-ons (5 Insurers)"]
        CHUNK["Sectional Text Chunker (ingest.py)"]
        EMBED["BAAI/bge-small-en Embedding Model (384-dim)"]
        CHROMA[("ChromaDB Vector Store (vectorstore/)")]
        RETRIEVE["Insurer-Scoped Semantic Retriever (retrieve.py)"]
    end

    subgraph FinancialLayer ["5. Deterministic Financial Subsystem (llm/rules.py)"]
        WORKSHOP["Itemized Workshop Repair Bill"]
        IMT["Indian Motor Tariff (IMT) Depreciation Engine"]
        EXCESS["Compulsory & Voluntary Excess Deductor"]
        MATH_OUT["Settlement Projection Ledger (Auditable)"]
    end

    subgraph CognitiveLayer ["6. Generative Explanation & Dialogue Subsystem (llm/)"]
        PROMPT["Strict Structured Prompt Formatter (prompts.py)"]
        GROQ["Groq Cloud LPU Inference (openai/gpt-oss-120b)"]
        SAFETY["Currency Integrity & Hallucination Auditor"]
        PDF_EXP["ReportLab Formal PDF Generator (pdf_report.py)"]
    end

    %% Workflow Connections
    UI --> WIZ
    WIZ --> IMG_IN
    IMG_IN --> PRE --> YOLO --> POST --> OVERLAY --> WIZ
    
    WIZ --> PDF_IN
    PDF_IN --> PARSER --> REGEX --> FUZZ --> WIZ
    
    POST -.-> RETRIEVE
    REGEX -.-> RETRIEVE
    WORDING --> CHUNK --> EMBED --> CHROMA
    CHROMA <--> RETRIEVE
    
    POST --> WORKSHOP --> IMT
    REGEX --> IMT --> EXCESS --> MATH_OUT
    
    POST --> PROMPT
    REGEX --> PROMPT
    RETRIEVE --> PROMPT
    MATH_OUT --> PROMPT
    PROMPT --> GROQ --> SAFETY --> WIZ
    SAFETY --> PDF_EXP
    
    MATH_OUT -.-> CHAT
    RETRIEVE -.-> CHAT
    CHAT <--> GROQ
```

---

## 3. Data Flow Diagrams (DFD)

### 3.1 DFD Level 0: Context Diagram
```mermaid
flowchart LR
    CLAIMANT((Vehicle Owner / Claimant))
    SYSTEM[AI Automobile Damage Detection & Insurance Claim Assistant]
    SURVEYOR((Licensed Surveyor / Insurer))

    CLAIMANT -->|1. Accident Intimation FNOL| SYSTEM
    CLAIMANT -->|2. Vehicle Damage Photo| SYSTEM
    CLAIMANT -->|3. Policy Certificate PDF| SYSTEM
    
    SYSTEM -->|1. Interactive Damage Segmentation| CLAIMANT
    SYSTEM -->|2. Itemized Claim Ledger| CLAIMANT
    SYSTEM -->|3. Grounded Policy Explanations| CLAIMANT
    SYSTEM -->|4. Interactive Chatbot Dialogue| CLAIMANT
    SYSTEM -->|5. Formal Inspection PDF Report| SURVEYOR
```

---

### 3.2 DFD Level 1: Subsystem Interaction
```mermaid
flowchart TD
    P1[1.0 Ingest FNOL & Schedule]
    P2[2.0 Verify Policy Consistency]
    P3[3.0 Segment Vehicle Damage]
    P4[4.0 Retrieve Grounded Policy Clauses]
    P5[5.0 Calculate Statutory Settlement]
    P6[6.0 Synthesize Explanation & Chat]
    P7[7.0 Export Audit Report]

    D1[("Session State Memory")]
    D2[("ChromaDB Vector Storage")]
    D3[("Policy PDF Corpus")]

    P1 --> D1
    D1 --> P2
    P2 --> D1
    
    D1 --> P3
    P3 --> D1
    
    D3 --> D2
    D1 --> P4
    D2 <--> P4
    P4 --> D1
    
    D1 --> P5
    P5 --> D1
    
    D1 --> P6
    P6 --> D1
    
    D1 --> P7
```

---

### 3.3 DFD Level 2: Deep Dive into Core Functional Modules

#### 3.3.1 Level 2: Computer Vision Pipeline (`vision/`)
```mermaid
flowchart LR
    RAW[RGB Image] --> RESIZE[Resize & Pad to 960x960]
    RESIZE --> TENSOR[Normalize to Float32 Tensor]
    TENSOR --> BACKBONE[YOLO CSPDarknet Backbone]
    BACKBONE --> PAN[Path Aggregation Neck]
    PAN --> HEAD_BOX[Detection Head: Coordinates & Classes]
    PAN --> HEAD_MASK[Proto-net Segmentation Head: 32 Prototypes]
    HEAD_BOX --> NMS[Non-Maximum Suppression IoU=0.7]
    HEAD_MASK --> MATMUL[Matrix Multiplication Mask Assembly]
    NMS --> CROPPED[Cropped & Scaled Boolean Mask]
    MATMUL --> CROPPED
    CROPPED --> OTSU[Vehicle Hull Estimator via Otsu Thresholding]
    OTSU --> AREA_CALC[Damaged Pixels / Vehicle Profile Pixels %]
    AREA_CALC --> SEV_ENGINE[Severity Classifier: Low / Mod / High]
    SEV_ENGINE --> OUT_JSON[Structured Detection Schema]
```

#### 3.3.2 Level 2: Deterministic IMT Claim Pipeline (`llm/rules.py`)
```mermaid
flowchart TD
    IN_ITEMS[Workshop Repair Items List] --> PARSE_MAT[Identify Part Material: Metal / Plastic / Glass / Paint / Labour]
    PARSE_MAT --> CHECK_ADDON{Active Zero-Dep Endorsement?}
    
    CHECK_ADDON -- YES --> ZERO_DEP[Set Part Dep Rate = 0.0]
    CHECK_ADDON -- NO --> SLAB_MAT[Apply IMT Statutory Slab]
    
    SLAB_MAT --> COND_RUBBER[Plastic/Rubber/Nylon -> 50%]
    SLAB_MAT --> COND_GLASS[Glass -> 0%]
    SLAB_MAT --> COND_FIBER[Fiber Glass -> 30%]
    SLAB_MAT --> COND_METAL[Metal -> Age Slabs 0% to 50%]
    SLAB_MAT --> COND_PAINT[Paint -> 50% on Material]
    
    ZERO_DEP --> SUM_DEP[Calculate Total Line Depreciation]
    COND_RUBBER --> SUM_DEP
    COND_GLASS --> SUM_DEP
    COND_FIBER --> SUM_DEP
    COND_METAL --> SUM_DEP
    COND_PAINT --> SUM_DEP
    
    SUM_DEP --> NET_ASSESSED[Net Assessed = Gross Estimate - Total Depreciation]
    NET_ASSESSED --> DEDUCT[Subtract Policy Excess from Schedule]
    DEDUCT --> CAP_IDV{Net > IDV?}
    CAP_IDV -- YES --> SETTLE_IDV[Payable = IDV - Deductible]
    CAP_IDV -- NO --> SETTLE_NET[Payable = max 0.0, Net Assessed - Deductible]
    SETTLE_IDV --> OUT_LEDGER[Return Immutable Calculation Dictionary]
    SETTLE_NET --> OUT_LEDGER
```

---

## 4. State Management & Inter-Module Communication

All 10 steps communicate through a centralized, reactive session state dictionary managed in `ui/state.py`. The table below outlines the state contract:

| Session Key | Producing Module | Consuming Modules | Data Type | Structural Description |
| :--- | :--- | :--- | :--- | :--- |
| `declaration` | `p1_vehicle_input.py` | `p2`, `p9`, `p10`, `surveyor_chat` | `dict` | Claimant Name, Registration, Make/Model, Accident Date, Time, Location, Stated Cause. |
| `parsed_schedule` | `p1_vehicle_input.py` | `p2`, `p7`, `p8`, `p9`, `p10` | `dict` | Extracted insurer name, policy number, IDV, deductible excess, validity dates, add-ons list. |
| `schedule_verification` | `p2_damage_detection.py`| `p2`, `p10` | `dict` | RapidFuzz similarity scores, date validity boolean, mismatch warnings. |
| `input_image_bytes` | `p3_detection_results.py`| `p4`, `p10` | `bytes` | Raw binary image buffer from camera or uploader. |
| `damage_report` | `p4_policy_upload.py` | `p5`, `p6`, `p7`, `p8`, `p9`, `p10` | `dict` | Detections array (class, bbox, confidence, area %, severity), overall severity, total area %. |
| `annotated_image` | `p4_policy_upload.py` | `p5`, `p10` | `ndarray` | Alpha-blended visual image matrix with contours and label badges. |
| `workshop_items` | `p6_workshop_estimate.py`| `p8`, `p9`, `p10`, `surveyor_chat` | `list[dict]` | Itemized repair list (part/job name, material, repair action, gross amount). |
| `retrieved_chunks` | `p7_policy_retrieval.py` | `p9`, `p10`, `surveyor_chat` | `list[dict]` | ChromaDB chunks with metadata (insurer, section, cover, page number, similarity score). |
| `claim_calculation` | `p8_claim_estimation.py` | `p9`, `p10`, `surveyor_chat` | `dict` | Gross amount, depreciation subtotals, deductible, final net payable amount. |
| `final_report` | `p9_ai_explanation.py` | `p9`, `p10` | `dict` | Groq synthesized narrative, warning badges, source references, fallback flag. |
| `surveyor_chat_history` | `surveyor_chat.py` | `surveyor_chat.py` | `list[dict]` | Multi-turn user and AI conversational message turns with timestamp metadata. |

