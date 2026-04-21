import pandas as pd
import numpy as np
import shap
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Tuple
from app.services.model_loader import (
    crop_model, crop_label_encoder,
    crop_rf_model, crop_features
)

router = APIRouter()

class CropInput(BaseModel):
    N:           float = Field(..., ge=0, le=140, description="Nitrogen content (kg/ha)")
    P:           float = Field(..., ge=0, le=145, description="Phosphorous content (kg/ha)")
    K:           float = Field(..., ge=0, le=205, description="Potassium content (kg/ha)")
    temperature: float = Field(..., ge=0,  le=50,  description="Temperature (°C)")
    humidity:    float = Field(..., ge=0,  le=100, description="Relative humidity (%)")
    ph:          float = Field(..., ge=0,  le=14,  description="Soil pH")
    rainfall:    float = Field(..., ge=0,  le=300, description="Rainfall (mm)")

class CropRecommendation(BaseModel):
    recommended_crop: str
    top_3:            List[Tuple[str, float]]
    top_reasons:      List[Tuple[str, str, float]]
    confidence:       float

@router.post("/recommend", response_model=CropRecommendation)
def recommend_crop(data: CropInput):
    try:
        input_df = pd.DataFrame(
            [[data.N, data.P, data.K,
              data.temperature, data.humidity,
              data.ph, data.rainfall]],
            columns=crop_features
        )

        # Ensemble prediction
        pred_encoded = crop_model.predict(input_df)[0]
        pred_crop    = crop_label_encoder.inverse_transform([pred_encoded])[0]
        pred_proba   = crop_model.predict_proba(input_df)[0]

        # Top 3 crops
        top3_idx  = pred_proba.argsort()[-3:][::-1]
        top3      = [
            (crop_label_encoder.classes_[i], round(float(pred_proba[i]) * 100, 2))
            for i in top3_idx
        ]
        confidence = round(float(pred_proba[pred_encoded]) * 100, 2)

        # SHAP explanation using RF model
        explainer   = shap.TreeExplainer(crop_rf_model)
        shap_values = explainer.shap_values(input_df)
        best_class  = int(np.argmax(pred_proba))
        feat_contrib = dict(zip(crop_features, shap_values[best_class][0]))
        top_reasons  = sorted(
            feat_contrib.items(), key=lambda x: abs(x[1]), reverse=True
        )[:3]
        reasons = [
            (feat, "high" if val > 0 else "low", round(float(val), 4))
            for feat, val in top_reasons
        ]

        return CropRecommendation(
            recommended_crop=pred_crop,
            top_3=top3,
            top_reasons=reasons,
            confidence=confidence
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/crops")
def list_crops():
    return {
        "crops": sorted(crop_label_encoder.classes_.tolist()),
        "count": len(crop_label_encoder.classes_)
    }