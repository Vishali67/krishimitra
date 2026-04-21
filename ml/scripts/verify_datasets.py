import pandas as pd
import os
import json
from pathlib import Path

BASE = Path(__file__).parent.parent / "datasets"

GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def ok(msg):  print(f"  {GREEN}✓{RESET} {msg}")
def err(msg): print(f"  {RED}✗{RESET} {msg}")
def info(msg):print(f"  {YELLOW}→{RESET} {msg}")
def header(title): print(f"\n{BOLD}{'─'*50}\n  {title}\n{'─'*50}{RESET}")

# ── 1. Crop Recommendation ────────────────────────────
header("Dataset 1 — Crop Recommendation")
try:
    df = pd.read_csv(BASE / "Crop_recommendation.csv")
    expected = ['N','P','K','temperature','humidity','ph','rainfall','label']
    missing  = [c for c in expected if c not in df.columns]
    if missing:
        err(f"Missing columns: {missing}")
    else:
        ok(f"All columns present: {list(df.columns)}")
    ok(f"Shape: {df.shape[0]} rows × {df.shape[1]} cols")
    ok(f"Crops ({df['label'].nunique()}): {sorted(df['label'].unique())}")
    info(f"Null values: {df.isnull().sum().sum()}")
    info(f"Sample row:\n{df.iloc[0].to_dict()}")
except FileNotFoundError:
    err("File not found — check ml/datasets/ for Crop_recommendation.csv")

# ── 2. Crop Yield Prediction ──────────────────────────
header("Dataset 2 — Crop Yield Prediction")
try:
    # try common filenames
    for fname in ["yield_df.csv", "crop_yield.csv", "Crop_yield.csv"]:
        fpath = BASE / fname
        if fpath.exists():
            df = pd.read_csv(fpath)
            ok(f"Loaded: {fname}")
            ok(f"Shape: {df.shape[0]} rows × {df.shape[1]} cols")
            ok(f"Columns: {list(df.columns)}")
            info(f"Null values: {df.isnull().sum().sum()}")
            info(f"Unique crops: {df.iloc[:,df.columns.str.lower().tolist().index('crop') if 'crop' in df.columns.str.lower().tolist() else 2].nunique()}")
            break
    else:
        err("No yield CSV found — check ml/datasets/ folder")
except Exception as e:
    err(f"Error reading yield dataset: {e}")

# ── 3. Plant Disease Images ───────────────────────────
header("Dataset 3 — Plant Disease (Image folders)")
disease_root = None
for candidate in [
    BASE / "New Plant Diseases Dataset(Augmented)",
    BASE / "new-plant-diseases-dataset",
    BASE / "PlantVillage",
]:
    if candidate.exists():
        disease_root = candidate
        break

if disease_root:
    ok(f"Found at: {disease_root.name}")
    train_dir = disease_root / "train"
    valid_dir = disease_root / "valid"
    if train_dir.exists():
        classes = [d.name for d in train_dir.iterdir() if d.is_dir()]
        ok(f"Train classes: {len(classes)}")
        total_images = sum(len(list(c.iterdir())) for c in train_dir.iterdir() if c.is_dir())
        ok(f"Total train images: {total_images:,}")
        info(f"First 5 classes: {classes[:5]}")
    else:
        err("train/ subfolder not found inside disease dataset")
    if valid_dir.exists():
        val_images = sum(len(list(c.iterdir())) for c in valid_dir.iterdir() if c.is_dir())
        ok(f"Validation images: {val_images:,}")
else:
    err("Plant disease folder not found — check ml/datasets/")

# ── 4. Fertilizer Recommendation ─────────────────────
header("Dataset 4 — Fertilizer Recommendation")
try:
    for fname in ["Fertilizer Prediction.csv", "fertilizer_prediction.csv", "Fertilizer_Prediction.csv"]:
        fpath = BASE / fname
        if fpath.exists():
            df = pd.read_csv(fpath)
            ok(f"Loaded: {fname}")
            ok(f"Shape: {df.shape}")
            ok(f"Columns: {list(df.columns)}")
            info(f"Fertilizer types: {df.iloc[:,-1].unique()}")
            info(f"Null values: {df.isnull().sum().sum()}")
            break
    else:
        err("Fertilizer CSV not found — check ml/datasets/")
except Exception as e:
    err(f"Error: {e}")

# ── 5. Market Price Data ──────────────────────────────
header("Dataset 5 — Market Price Data")
found = False
for fname in ["market_prices.csv", "agmarknet.csv", "Price.csv",
              "commodity_prices.csv", "CMO_MSP_Mandi.csv"]:
    fpath = BASE / fname
    if fpath.exists():
        df = pd.read_csv(fpath)
        ok(f"Loaded: {fname}")
        ok(f"Shape: {df.shape}")
        ok(f"Columns: {list(df.columns)}")
        info(f"Null values: {df.isnull().sum().sum()}")
        found = True
        break
if not found:
    # scan for any CSV with price-like columns
    csvs = list(BASE.glob("*.csv"))
    price_files = []
    for csv in csvs:
        try:
            cols = pd.read_csv(csv, nrows=0).columns.str.lower().tolist()
            if any(k in " ".join(cols) for k in ["price","modal","mandi","market"]):
                price_files.append(csv.name)
        except:
            pass
    if price_files:
        info(f"Possible price files found: {price_files}")
        info("Update the filename list in this script to match")
    else:
        err("No market price CSV found — we'll use a fallback static dataset in Phase 3")

# ── Summary ───────────────────────────────────────────
header("Verification Complete")
print(f"""
  {BOLD}Next step:{RESET} Run Phase 3 — ML model training notebooks
  Start with: ml/notebooks/01_crop_recommendation.ipynb
""")