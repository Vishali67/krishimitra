import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Tuple
from app.services.model_loader import (
    fertilizer_model,
    fertilizer_enc_soil,
    fertilizer_enc_crop,
    fertilizer_enc_label,
    fertilizer_meta
)

router = APIRouter()

FEATURES = fertilizer_meta["features"]

class FertilizerInput(BaseModel):
    temperature:  float = Field(..., description="Temperature (°C)")
    humidity:     float = Field(..., description="Humidity (%)")
    moisture:     float = Field(..., description="Soil moisture (%)")
    soil_type:    str   = Field(..., description="Soil type")
    crop_type:    str   = Field(..., description="Crop type")
    nitrogen:     float = Field(..., ge=0, description="Nitrogen (kg/ha)")
    potassium:    float = Field(..., ge=0, description="Potassium (kg/ha)")
    phosphorous:  float = Field(..., ge=0, description="Phosphorous (kg/ha)")

class FertilizerResult(BaseModel):
    recommended_fertilizer: str
    top_3:                  List[Tuple[str, float]]
    soil_types:             List[str]
    crop_types:             List[str]

@router.post("/recommend", response_model=FertilizerResult)
def recommend_fertilizer(data: FertilizerInput):
    try:
        if data.soil_type not in fertilizer_meta["soil_types"]:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown soil type. Available: {fertilizer_meta['soil_types']}"
            )
        if data.crop_type not in fertilizer_meta["crop_types"]:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown crop type. Available: {fertilizer_meta['crop_types']}"
            )

        soil_enc = fertilizer_enc_soil.transform([data.soil_type])[0]
        crop_enc = fertilizer_enc_crop.transform([data.crop_type])[0]

        input_df = pd.DataFrame(
            [[data.temperature, data.humidity, data.moisture,
              soil_enc, crop_enc,
              data.nitrogen, data.potassium, data.phosphorous]],
            columns=FEATURES
        )

        pred_enc   = fertilizer_model.predict(input_df)[0]
        pred_fert  = fertilizer_enc_label.inverse_transform([pred_enc])[0]
        pred_proba = fertilizer_model.predict_proba(input_df)[0]

        top3_idx = pred_proba.argsort()[-3:][::-1]
        top3     = [
            (fertilizer_enc_label.classes_[i], round(float(pred_proba[i]) * 100, 1))
            for i in top3_idx
        ]

        return FertilizerResult(
            recommended_fertilizer=pred_fert,
            top_3=top3,
            soil_types=fertilizer_meta["soil_types"],
            crop_types=fertilizer_meta["crop_types"]
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/options")
def get_options():
    return {
        "soil_types": fertilizer_meta["soil_types"],
        "crop_types": fertilizer_meta["crop_types"],
        "fertilizers": fertilizer_meta["fertilizers"]
    }