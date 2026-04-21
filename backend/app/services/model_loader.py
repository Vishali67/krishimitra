import joblib
import json
import numpy as np
from pathlib import Path
import tensorflow as tf

MODELS_DIR = Path(__file__).parent.parent / "models"

# ── Crop recommendation ───────────────────────────────
crop_model         = joblib.load(MODELS_DIR / "crop_model.pkl")
crop_label_encoder = joblib.load(MODELS_DIR / "crop_label_encoder.pkl")
crop_rf_model      = joblib.load(MODELS_DIR / "crop_rf_model.pkl")

with open(MODELS_DIR / "crop_classes.json") as f:
    crop_classes = json.load(f)

with open(MODELS_DIR / "crop_features.json") as f:
    crop_features = json.load(f)

# ── Yield prediction ──────────────────────────────────
yield_model      = joblib.load(MODELS_DIR / "yield_model.pkl")
yield_enc_area   = joblib.load(MODELS_DIR / "yield_encoder_area.pkl")
yield_enc_crop   = joblib.load(MODELS_DIR / "yield_encoder_crop.pkl")

with open(MODELS_DIR / "yield_meta.json") as f:
    yield_meta = json.load(f)

# ── Disease detection ─────────────────────────────────
disease_model = tf.keras.models.load_model(MODELS_DIR / "disease_model.h5")

with open(MODELS_DIR / "disease_classes.json") as f:
    disease_classes = json.load(f)

# ── Fertilizer advisor ────────────────────────────────
fertilizer_model    = joblib.load(MODELS_DIR / "fertilizer_model.pkl")
fertilizer_enc_soil = joblib.load(MODELS_DIR / "fertilizer_encoder_soil.pkl")
fertilizer_enc_crop = joblib.load(MODELS_DIR / "fertilizer_encoder_crop.pkl")
fertilizer_enc_label= joblib.load(MODELS_DIR / "fertilizer_encoder_label.pkl")

with open(MODELS_DIR / "fertilizer_meta.json") as f:
    fertilizer_meta = json.load(f)

print("All models loaded successfully")