# Experimental Model Comparison & Research Analysis
**Project:** AI-Powered Automobile Damage Detection and Insurance Claim Assistant  
**Document Type:** Empirical Benchmark & Model Selection Analysis for Academic Publication  
**Target Venue:** IEEE Transactions on Intelligent Transportation Systems / Pattern Recognition / B.Tech Major Project Thesis  
**Date:** November 4, 2026  

---

## 1. Experimental Overview & Motivation

Automobile damage assessment presents unique computer vision challenges that distinguish it from standard object detection benchmarks (e.g., MS COCO, Pascal VOC):
1. **Severe Geometric and Topological Irregularity:** Dents, body creases, and sheet-metal tears lack standardized aspect ratios.
2. **Surface Specular Reflections & Photometric Artifacts:** Vehicle clear-coat paints produce complex environmental reflections that mimic scratches or mask true deformities.
3. **Severe Class Imbalance:** Severe accidents involving shattered windscreens or deployed airbags are statistically less frequent in natural driving than minor parking scratches and shopping-cart dents.
4. **Fine Scale Feature Loss:** Hairline paint scratches and narrow panel gaps require high spatial resolution to prevent feature attenuation during strided convolutions.

To rigorously address these challenges, five distinct YOLO-based instance segmentation configurations were trained and evaluated on an augmented variant of the **CarDD (Car Damage Dataset)** utilizing **Repeat Factor Sampling (RFS)**.

---

## 2. Experimental Setup & Training Hyperparameters

All five configurations were trained using an identical loss formulation, optimization policy, and data augmentation pipeline to ensure fair comparative benchmarking.

### 2.1 Hardware and Software Environment
* **Compute Platform:** NVIDIA L4 GPU (24GB VRAM) on Google Colab Pro
* **Deep Learning Framework:** PyTorch `2.11.0+cu130` with CUDA acceleration
* **Vision Library:** Ultralytics `8.4.190`
* **Numerical Libraries:** NumPy `2.1.3`, OpenCV `4.10.0`

### 2.2 Global Training Hyperparameters
* **Base Optimizer:** AdamW (`optimizer="AdamW"`)
* **Initial Learning Rate ($\text{lr}_0$):** $0.001$ with Cosine Annealing (`cos_lr=True`)
* **Final Learning Rate Ratio ($\text{lrf}$):** $0.01$ (decaying to $\text{lr}_{\text{final}} = 1.0 \times 10^{-5}$)
* **Weight Decay:** $0.0005$
* **Warmup Schedule:** 3 warmup epochs with initial momentum $0.8$ ramping to $0.95$
* **Training Epochs:** 50 epochs with Early Stopping Patience of 20 epochs
* **Loss Function Weights:** Box Loss gain $= 7.5$, Classification Loss gain $= 0.5$, Distribution Focal Loss (DFL) gain $= 1.5$
* **Data Augmentations:** Mosaic $= 1.0$, Mixup $= 0.15$, Copy-Paste $= 0.25$, Random Scale $= 0.6$, Rotation $= \pm 12.0^\circ$, Shear $= \pm 2.5^\circ$, Perspective $= 0.0008$, Translation $= \pm 0.15$, HSV-Hue $= 0.02$, HSV-Saturation $= 0.8$, HSV-Value $= 0.5$, Horizontal Flip $= 0.5$, Close-Mosaic $= 10$ epochs before completion.

---

## 3. The Five Evaluated Model Configurations

The five evaluated models explore architectural depth, width, and input spatial resolutions:

1. **YOLO11s-seg ($640 \times 640$):** Small architecture variant (base: `yolo11s-seg.pt`, batch size $= 16$). Represents the lightweight edge deployment baseline.
2. **YOLO11m-seg ($640 \times 640$):** Medium architecture variant of the YOLO11 family (base: `yolo11m-seg.pt`, batch size $= 8$).
3. **YOLO26m-seg ($640 \times 640$):** Medium architecture variant of the modern YOLO26 family (base: `yolo26m-seg.pt`, batch size $= 16$).
4. **YOLO26x-seg ($640 \times 640$):** Extra-large architecture variant (base: `yolo26x-seg.pt`, batch size $= 2$). Trained with memory-conservation overrides (`amp=True`, `mosaic=0.5`, `mixup=0.0`, `copy_paste=0.0`).
5. **YOLO26m-seg ($960 \times 960$):** High-resolution medium architecture variant (base: `yolo26m-seg.pt`, input resolution $= 960 \times 960$, batch size $= 8$).

---

## 4. Empirical Test-Set Benchmark Results

The table below presents the verified test-set evaluation results extracted directly from the empirical test evaluation logs (`Test_Evaluation/*/test_summary.txt`).

### 4.1 Bounding Box Detection Performance (Test Split)

| Model Configuration | Input Resolution | Batch Size | Precision ($P$) | Recall ($R$) | F1-Score | $\text{mAP}_{50}$ | $\text{mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11s-seg** | $640 \times 640$ | 16 | 0.7684 | 0.6980 | 0.7315 | 0.7512 | 0.5920 |
| **YOLO11m-seg** | $640 \times 640$ | 8 | 0.7928 | 0.7169 | 0.7509 | 0.7778 | 0.6230 |
| **YOLO26m-seg** | $640 \times 640$ | 16 | **0.8116** | 0.7215 | 0.7601 | 0.7855 | 0.6249 |
| **YOLO26x-seg** | $640 \times 640$ | 2 | 0.7552 | 0.7133 | 0.7315 | 0.7668 | 0.6073 |
| **YOLO26m-seg (Selected)** | **$960 \times 960$** | **8** | 0.7802 | **0.7675** | **0.7733** | **0.8100** | **0.6316** |

### 4.2 Instance Segmentation Mask Performance (Test Split)

| Model Configuration | Input Resolution | Batch Size | Mask Precision | Mask Recall | Mask F1 | $\text{Mask mAP}_{50}$ | $\text{Mask mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11s-seg** | $640 \times 640$ | 16 | 0.7640 | 0.6952 | 0.7280 | 0.7445 | 0.5480 |
| **YOLO11m-seg** | $640 \times 640$ | 8 | 0.7916 | 0.7158 | 0.7497 | 0.7704 | 0.5751 |
| **YOLO26m-seg** | $640 \times 640$ | 16 | **0.8208** | 0.7223 | 0.7641 | 0.7854 | 0.5936 |
| **YOLO26x-seg** | $640 \times 640$ | 2 | 0.7582 | 0.7146 | 0.7336 | 0.7618 | 0.5750 |
| **YOLO26m-seg (Selected)** | **$960 \times 960$** | **8** | 0.7908 | **0.7591** | **0.7740** | **0.8033** | **0.6001** |

---

## 5. Per-Class Performance Analysis

Empirical evaluation reveals distinct performance bands across individual damage categories. Below are the per-class metrics from the verified test evaluation:

```
Category-Level Metric Breakdown:
├── High-Contrast / Structural Components (Easiest to Segment):
│   ├── glass shatter: Mask mAP50 = 0.9787 | Precision = 0.9209 | Recall = 0.9718
│   ├── tire flat:     Mask mAP50 = 0.8948 | Precision = 0.9008 | Recall = 0.8518
│   └── lamp broken:   Mask mAP50 = 0.8945 | Precision = 0.8944 | Recall = 0.8261
│
└── Deformable / Surface-Level Anomalies (Hardest to Segment):
    ├── scratch:       Mask mAP50 = 0.6603 | Precision = 0.7065 | Recall = 0.5644
    ├── dent:          Mask mAP50 = 0.6424 | Precision = 0.7136 | Recall = 0.5596
    └── crack:         Mask mAP50 = 0.5516 | Precision = 0.6133 | Recall = 0.5212
```

### Technical Root Causes for Class Performance Disparities:
1. **Glass Shatter & Broken Lamps:** Possess distinct high-frequency edge textures, shattered spider-web patterns, and photometric discontinuities that produce sharp gradients in early convolutional layers.
2. **Dents & Scratches:** Often occur on smooth metallic panels where specular reflections create false contours. A shallow dent has no missing material or edge boundary; it manifests purely as a distortion of reflected light. The $960 \times 960$ resolution directly mitigates this by providing fine-grained spatial gradients.

---

## 6. Comprehensive Selection Rationale for `YOLO26m-seg` at $960 \times 960$

The final model selected for production deployment in `models/best_cardd_yolo26m_960_seg.pt` is **YOLO26m-seg at $960 \times 960$**. The experimental evidence justifies this decision across four critical dimensions:

### 1. Superior Mask Segmentation Accuracy ($\text{mAP}_{50} = 80.33\%$)
In insurance claim processing, repair estimates depend directly on the **pixel surface area** of the damaged region. `YOLO26m-seg (960)` achieved the highest segmentation mask $\text{mAP}_{50}$ ($0.8033$) and highest $\text{mAP}_{50\text{--}95}$ ($0.6001$) among all five configurations, outperforming its $640 \times 640$ counterpart by $+1.79\%$ and $+0.65\%$ respectively.

### 2. Industry-Critical Recall Advantage ($75.91\%$)
In automated insurance underwriting, **false negatives are far more damaging than slight precision variations**. A false negative (missed dent or crack) produces an understated repair bill, leading to customer disputes and surveyor rejection. `YOLO26m-seg (960)` achieved a recall of **$75.91\%$**, substantially exceeding all other models (which hovered between $69.5\%$ and $72.2\%$).

### 3. $2.25\times$ Greater Spatial Sampling for Small Damages
Increasing the input dimension from $640 \times 640$ ($409,600$ pixels) to $960 \times 960$ ($921,600$ pixels) increases pixel density by **$225\%$**. In feature pyramid networks with downsampling strides of $\{8, 16, 32\}$, a small $15\text{px}$ hairline scratch at $640\text{px}$ is compressed to sub-pixel activations at the P5 feature level. At $960\text{px}$, it retains adequate receptive field representation, dramatically boosting detection of fine cracks and scratches.

### 4. Overcoming the Extra-Large Model Degradation Trap (`YOLO26x-seg`)
Empirical testing revealed that `YOLO26x-seg` performed worse than `YOLO26m-seg` (Mask $\text{mAP}_{50}$ dropped to $76.18\%$). Because the 26x model has over 70 million parameters, fitting it into GPU VRAM forced a minimal batch size ($N=2$) and required disabling rich regularizations (Mixup, Copy-Paste). This resulted in batch-norm instability, gradient noise, and overfitting. `YOLO26m-seg` at $960 \times 960$ provided the ideal capacity-to-regularization balance.

---

## 7. Comparative Summary Matrix

| Metric Dimension | YOLO11s ($640$) | YOLO11m ($640$) | YOLO26m ($640$) | YOLO26x ($640$) | **YOLO26m ($960$) [SELECTED]** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Mask $\text{mAP}_{50}$** | $0.7445$ | $0.7704$ | $0.7854$ | $0.7618$ | **$0.8033$ (Rank 1)** |
| **Mask $\text{mAP}_{50\text{--}95}$** | $0.5480$ | $0.5751$ | $0.5936$ | $0.5750$ | **$0.6001$ (Rank 1)** |
| **Mask Recall ($R$)** | $0.6952$ | $0.7158$ | $0.7223$ | $0.7146$ | **$0.7591$ (Rank 1)** |
| **Box $\text{mAP}_{50}$** | $0.7512$ | $0.7778$ | $0.7855$ | $0.7668$ | **$0.8100$ (Rank 1)** |
| **Box Recall ($R$)** | $0.6980$ | $0.7169$ | $0.7215$ | $0.7133$ | **$0.7675$ (Rank 1)** |
| **Spatial Resolution** | Low ($0.41\text{MP}$) | Low ($0.41\text{MP}$) | Low ($0.41\text{MP}$) | Low ($0.41\text{MP}$) | **High ($0.92\text{MP}$)** |
| **Production Fit** | High Latency Edge | Baseline | Intermediate | Overparameterized | **Optimal Pareto Frontier** |

