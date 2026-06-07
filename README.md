# 🔥 FireCast — Predicting Wildfire Severity Using Machine Learning

**Student:** Husensab Walikar | **SRN:** PES1PG25CA281  
**Domain:** Environment & Climate (Section E) | **SDG:** 13 — Climate Action  
**Institution:** PES University | **Year:** 2025–26

---

## Overview

FireCast is a supervised Machine Learning system that predicts **US wildfire severity** using 2.3 million real fire records (1992–2020) from the US Forest Service Fire Occurrence Database (FPA-FOD).

Two parallel prediction tasks:

| Task | Target | Models |
|------|--------|--------|
| **Regression** | Exact acres burned (`FIRE_SIZE`) | Linear Regression · Decision Tree · Random Forest · XGBoost |
| **Classification** | 3-Tier tactical response level (Small / Medium / Large) | Logistic Regression · Decision Tree · Random Forest · XGBoost |

---

## Dataset

| | |
|---|---|
| **Name** | US Wildfire Records 6th Edition (FPA-FOD) |
| **Source** | [US Forest Service](https://www.fs.usda.gov/rds/archive/catalog/RDS-2013-0009.6) · [Kaggle mirror](https://www.kaggle.com/datasets/behroozsohrabi/us-wildfire-records-6th-edition) |
| **Size** | 2,303,566 rows × 38 columns |
| **Period** | 1992 – 2020 |
| **States** | All 50 US states |

### Key Columns Used

| Column | Description |
|--------|-------------|
| `FIRE_YEAR` | Year the fire was discovered |
| `DISCOVERY_DATE` | Date the fire was reported |
| `NWCG_CAUSE_CLASSIFICATION` | Human-caused vs Natural (lightning) |
| `FIRE_SIZE` | Acres burned — **regression target** |
| `FIRE_SIZE_CLASS` | Size class A–G — mapped to **3-tier classification target** |
| `STATE` | US state where fire occurred |
| `LATITUDE` / `LONGITUDE` | Geographic coordinates |
| `SOURCE_SYSTEM_TYPE` | Reporting agency type (FED / NON-FED / OTHER) |
| `OWNER_DESCR` | Land ownership (USFS / BLM / State / Private …) |

---

## 3-Tier Classification Target

Instead of predicting the original 7-class A–G scale (heavily imbalanced), fires are grouped into three tactically meaningful response levels:

| Tier | Classes | Acres | Response Needed |
|------|---------|-------|-----------------|
| **0 — Small** | A, B | < 10 acres | Local crew |
| **1 — Medium** | C, D, E | 10 – 999 acres | Multi-agency coordination |
| **2 — Large** | F, G | ≥ 1,000 acres | National mobilisation |

---

## Project Structure

```
FireCast/
├── FireCast_Final.ipynb        ← Main production notebook (13 phases)
├── Data/
│   ├── data.sqlite             ← Raw database (1.1 GB)
│   └── data.csv                ← Raw CSV (1.0 GB)
├── firecast_processed/         ← Preprocessed train/test splits (parquet)
│   ├── X_train.parquet
│   ├── X_test.parquet
│   ├── yc_train.parquet        ← Classification labels
│   ├── yc_test.parquet
│   ├── ylog_train.parquet      ← Regression labels (log1p)
│   └── ylog_test.parquet
├── models/                     ← Saved trained models
│   ├── xgb_regressor.pkl       ← Best regression model
│   ├── xgb_classifier.pkl      ← Best classification model
│   ├── rf_regressor.pkl
│   ├── rf_classifier.pkl
│   ├── scaler.pkl              ← StandardScaler (for baselines)
│   └── label_encoders.pkl      ← LabelEncoders for categorical features
└── .venv/                      ← Python virtual environment
```

---

## Notebook Structure (`FireCast_Final.ipynb`)

| Phase | Description |
|-------|-------------|
| **1** | Problem definition, library imports, global configuration |
| **2** | Data loading from SQLite, memory optimisation |
| **3** | Missing value detection & handling, deduplication |
| **4** | EDA — 6 visualisations (distribution, class imbalance, time trend, seasonality, geographic map, correlation heatmap) |
| **5** | Feature engineering — date decomposition, cyclical encoding, label encoding |
| **6** | Train/test split (80/20 stratified), feature scaling, parquet export |
| **7** | Baseline models — Linear Regression + Logistic Regression |
| **8** | Decision Tree — Regressor + Classifier |
| **9** | Random Forest — Regressor + Classifier |
| **10** | XGBoost — Regressor + Classifier |
| **11** | Model comparison tables + confusion matrices + classification report |
| **12** | Feature importance analysis (Random Forest + XGBoost) |
| **13** | Model saving + usage guide + prediction demo |

---

## Features Engineered

| Feature | Source | Description |
|---------|--------|-------------|
| `MONTH` | `DISCOVERY_DATE` | Month (1–12) |
| `DAY_OF_YEAR` | `DISCOVERY_DATE` | Day number (1–366) |
| `MONTH_SIN` / `MONTH_COS` | `MONTH` | Cyclical encoding — captures Jan ≈ Dec |
| `SEASON` | `MONTH` | 0=Winter · 1=Spring · 2=Summer · 3=Fall |
| `STATE` | Encoded | LabelEncoded state (0–49) |
| `NWCG_CAUSE_CLASSIFICATION` | Encoded | Human / Natural / Unknown |
| `SOURCE_SYSTEM_TYPE` | Encoded | FED / NON-FED / OTHER |
| `OWNER_DESCR` | Encoded | Land ownership category |

---

## Evaluation Metrics

| Task | Metrics |
|------|---------|
| **Regression** | MAE · RMSE · R² (on log₁₊ scale) |
| **Classification** | Accuracy · F1 (weighted) · Confusion Matrix · Classification Report |

---

## Setup & Usage

### 1. Install dependencies

```bash
pip install numpy pandas matplotlib seaborn scikit-learn xgboost joblib pyarrow
```

Or using the project's virtual environment:

```bash
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux
```

### 2. Open the notebook

```bash
jupyter notebook FireCast_Final.ipynb
```

Then **Run All Cells** (Kernel → Restart & Run All).

> **Note:** Random Forest and XGBoost training cells may take 5–20 minutes on a standard laptop depending on CPU cores. All other phases are fast.

### 3. Use saved models

```python
import joblib, numpy as np, pandas as pd

xgb_cls = joblib.load('./models/xgb_classifier.pkl')
xgb_reg = joblib.load('./models/xgb_regressor.pkl')
les      = joblib.load('./models/label_encoders.pkl')

def safe_encode(le, val):
    return le.transform([val])[0] if val in le.classes_ else le.transform([le.classes_[0]])[0]

month = 8  # August
row = pd.DataFrame([{
    'FIRE_YEAR'                 : 2020,
    'NWCG_CAUSE_CLASSIFICATION' : safe_encode(les['NWCG_CAUSE_CLASSIFICATION'], 'Natural'),
    'STATE'                     : safe_encode(les['STATE'], 'CA'),
    'LATITUDE'                  : 37.5,
    'LONGITUDE'                 : -119.5,
    'SOURCE_SYSTEM_TYPE'        : safe_encode(les['SOURCE_SYSTEM_TYPE'], 'FED'),
    'OWNER_DESCR'               : safe_encode(les['OWNER_DESCR'], 'USFS'),
    'MONTH'                     : month,
    'DAY_OF_YEAR'               : month * 30,
    'MONTH_SIN'                 : np.sin(2 * np.pi * month / 12),
    'MONTH_COS'                 : np.cos(2 * np.pi * month / 12),
    'SEASON'                    : 2,  # Summer
}])

acres = np.expm1(xgb_reg.predict(row)[0])
tier  = int(xgb_cls.predict(row)[0])

TIERS = {0: 'Small (A-B)', 1: 'Medium (C-E)', 2: 'Large (F-G)'}
print(f'Predicted: {acres:,.0f} acres — {TIERS[tier]}')
```

---

## SDG Alignment

| SDG | Connection |
|-----|-----------|
| **SDG 13 — Climate Action** | Data-driven wildfire risk assessment enables early warning, better resource allocation, and quantifies climate-related fire trend increases over 1992–2020 |
| **SDG 12 — Responsible Consumption** | Identifying human-caused fire patterns reveals avoidable resource waste from preventable fires |

---

## Key Findings

1. **Geography is the strongest predictor** — Latitude/longitude explain most of the variance in fire size; western states burn larger
2. **Seasonality drives severity** — July–September fires are 3× more likely to become large (F–G class)
3. **Fires are getting larger** — The `FIRE_YEAR` feature has positive importance, reflecting the measurable growth in large fires over 1992–2020
4. **Human vs Natural cause matters** — Lightning fires in remote locations tend to grow larger than human-caused fires caught early
5. **XGBoost outperforms all baselines** — Consistent with its known strength on structured tabular data

---

*FireCast | PES University 2025-26 | SDG 13: Climate Action*
