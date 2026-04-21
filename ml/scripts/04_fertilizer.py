import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
import json
import warnings
warnings.filterwarnings('ignore')

from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline

print("All imports successful")

# ── Paths ─────────────────────────────────────────────
DATA_PATH  = Path("ml/datasets/Fertilizer Prediction.csv")
MODELS_DIR = Path("ml/trained_models")
MODELS_DIR.mkdir(exist_ok=True)

# ── Load data ─────────────────────────────────────────
df = pd.read_csv(DATA_PATH)

# Clean column names — strip whitespace
df.columns = df.columns.str.strip()

print(f"\nShape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"\nNull values: {df.isnull().sum().sum()}")
print(f"\nFertilizer types: {sorted(df['Fertilizer Name'].unique())}")
print(f"Soil types:       {sorted(df['Soil Type'].unique())}")
print(f"Crop types:       {sorted(df['Crop Type'].unique())}")
print(f"\nSample rows:")
print(df.head())

# ── EDA ───────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Fertilizer distribution
df['Fertilizer Name'].value_counts().plot(
    kind='bar', ax=axes[0], color='#5DCAA5', edgecolor='white'
)
axes[0].set_title('Fertilizer distribution')
axes[0].set_xlabel('Fertilizer')
axes[0].tick_params(axis='x', rotation=45)

# NPK averages by fertilizer
npk_avg = df.groupby('Fertilizer Name')[['Nitrogen','Phosphorous','Potassium']].mean()
npk_avg.plot(kind='bar', ax=axes[1], color=['#7F77DD','#5DCAA5','#D85A30'],
             edgecolor='white')
axes[1].set_title('Avg NPK by fertilizer')
axes[1].tick_params(axis='x', rotation=45)

# Soil type distribution
df['Soil Type'].value_counts().plot(
    kind='bar', ax=axes[2], color='#EF9F27', edgecolor='white'
)
axes[2].set_title('Soil type distribution')
axes[2].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('ml/notebooks/eda_fertilizer.png', dpi=100, bbox_inches='tight')
plt.show()
print("\nEDA saved")

# ── Preprocessing ─────────────────────────────────────
df_model = df.copy()

# Encode categorical features
le_soil  = LabelEncoder()
le_crop  = LabelEncoder()
le_fert  = LabelEncoder()

df_model['Soil_enc']  = le_soil.fit_transform(df_model['Soil Type'])
df_model['Crop_enc']  = le_crop.fit_transform(df_model['Crop Type'])
df_model['Fert_enc']  = le_fert.fit_transform(df_model['Fertilizer Name'])

FEATURES = ['Temparature', 'Humidity', 'Moisture',
            'Soil_enc', 'Crop_enc',
            'Nitrogen', 'Potassium', 'Phosphorous']
TARGET   = 'Fert_enc'

X = df_model[FEATURES]
y = df_model[TARGET]

print(f"\nFeatures: {FEATURES}")
print(f"Target classes ({y.nunique()}): {list(le_fert.classes_)}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train: {X_train.shape[0]} | Test: {X_test.shape[0]}")

# ── Train models ──────────────────────────────────────
print("\nTraining Random Forest...")
rf = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train, y_train)
rf_pred = rf.predict(X_test)
rf_acc  = accuracy_score(y_test, rf_pred)
print(f"Random Forest accuracy: {rf_acc:.4f}")

print("\nTraining Gradient Boosting...")
gb = GradientBoostingClassifier(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=5,
    random_state=42
)
gb.fit(X_train, y_train)
gb_pred = gb.predict(X_test)
gb_acc  = accuracy_score(y_test, gb_pred)
print(f"Gradient Boosting accuracy: {gb_acc:.4f}")

# Cross validation on best model
best_model      = rf if rf_acc >= gb_acc else gb
best_model_name = "RandomForest" if rf_acc >= gb_acc else "GradientBoosting"
best_pred       = rf_pred if rf_acc >= gb_acc else gb_pred

cv_scores = cross_val_score(best_model, X, y, cv=5, scoring='accuracy')
print(f"\nBest model: {best_model_name}")
print(f"5-fold CV:  {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# ── Classification report ─────────────────────────────
print("\nClassification Report:")
print(classification_report(
    y_test, best_pred,
    target_names=le_fert.classes_
))

# ── Feature importance ────────────────────────────────
feat_imp = pd.Series(best_model.feature_importances_, index=FEATURES)
feat_imp_sorted = feat_imp.sort_values(ascending=True)

plt.figure(figsize=(8, 5))
feat_imp_sorted.plot(kind='barh', color='#7F77DD')
plt.title(f'Feature importance — {best_model_name}')
plt.xlabel('Importance')
plt.tight_layout()
plt.savefig('ml/notebooks/importance_fertilizer.png', dpi=100, bbox_inches='tight')
plt.show()
print("Feature importance plot saved")

# ── Prediction function ───────────────────────────────
def recommend_fertilizer(temperature, humidity, moisture,
                          soil_type, crop_type,
                          nitrogen, potassium, phosphorous):
    """
    Returns fertilizer recommendation with confidence scores.
    """
    if soil_type not in le_soil.classes_:
        raise ValueError(f"Unknown soil type. Available: {list(le_soil.classes_)}")
    if crop_type not in le_crop.classes_:
        raise ValueError(f"Unknown crop type. Available: {list(le_crop.classes_)}")

    soil_enc = le_soil.transform([soil_type])[0]
    crop_enc = le_crop.transform([crop_type])[0]

    input_df = pd.DataFrame(
        [[temperature, humidity, moisture,
          soil_enc, crop_enc,
          nitrogen, potassium, phosphorous]],
        columns=FEATURES
    )

    pred_enc   = best_model.predict(input_df)[0]
    pred_fert  = le_fert.inverse_transform([pred_enc])[0]
    pred_proba = best_model.predict_proba(input_df)[0]

    top3_idx   = pred_proba.argsort()[-3:][::-1]
    top3       = [(le_fert.classes_[i], round(pred_proba[i]*100, 1))
                  for i in top3_idx]

    print(f"Recommended fertilizer: {pred_fert}")
    print(f"\nTop 3 suggestions:")
    for fert, prob in top3:
        print(f"  {fert:<15} {prob:.1f}%")

    return pred_fert, top3

# Test
print("\nTest prediction:")
recommend_fertilizer(
    temperature=26,
    humidity=52,
    moisture=38,
    soil_type='Sandy',
    crop_type='Maize',
    nitrogen=37,
    potassium=0,
    phosphorous=0
)

# ── Export models ─────────────────────────────────────
print("\nSaving models...")
joblib.dump(best_model, MODELS_DIR / "fertilizer_model.pkl")
joblib.dump(le_soil,    MODELS_DIR / "fertilizer_encoder_soil.pkl")
joblib.dump(le_crop,    MODELS_DIR / "fertilizer_encoder_crop.pkl")
joblib.dump(le_fert,    MODELS_DIR / "fertilizer_encoder_label.pkl")

meta = {
    "model":          best_model_name,
    "features":       FEATURES,
    "accuracy":       round(max(rf_acc, gb_acc), 4),
    "cv_mean":        round(cv_scores.mean(), 4),
    "soil_types":     list(le_soil.classes_),
    "crop_types":     list(le_crop.classes_),
    "fertilizers":    list(le_fert.classes_)
}
with open(MODELS_DIR / "fertilizer_meta.json", "w") as f:
    json.dump(meta, f, indent=2)

print("Saved:")
for f in sorted(MODELS_DIR.glob("fertilizer*")):
    print(f"  {f.name:<45} {f.stat().st_size/1024:.1f} KB")

# ── Verify saved model ────────────────────────────────
print("\nVerifying saved model...")
loaded_model    = joblib.load(MODELS_DIR / "fertilizer_model.pkl")
loaded_le_soil  = joblib.load(MODELS_DIR / "fertilizer_encoder_soil.pkl")
loaded_le_crop  = joblib.load(MODELS_DIR / "fertilizer_encoder_crop.pkl")
loaded_le_fert  = joblib.load(MODELS_DIR / "fertilizer_encoder_label.pkl")

soil_enc = loaded_le_soil.transform(['Sandy'])[0]
crop_enc = loaded_le_crop.transform(['Maize'])[0]

test_input = pd.DataFrame(
    [[26, 52, 38, soil_enc, crop_enc, 37, 0, 0]],
    columns=FEATURES
)
pred = loaded_le_fert.inverse_transform(
    loaded_model.predict(test_input)
)[0]

print(f"Loaded model prediction: {pred}")
print("Fertilizer model verified and ready for API")