import pandas as pd
import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.model_loader import (
    yield_model, yield_enc_area,
    yield_enc_crop, yield_meta
)

router = APIRouter()

CROP_MAPPING = {
    "Rice":      "Rice, paddy",
    "Potato":    "Potatoes",
    "Soybean":   "Soybeans",
    "Maize":     "Maize",
    "Wheat":     "Wheat",
    "Coffee":    "Coffee, green",
    "Cotton":    "Seed cotton",
    "Sugarcane": "Sugar cane",
}

FEATURES = yield_meta["features"]

class YieldInput(BaseModel):
    area:        str   = Field(..., description="Country or region name")
    crop:        str   = Field(..., description="Crop name")
    year:        int   = Field(..., ge=2000, le=2030)
    rainfall:    float = Field(..., ge=0,    description="Annual rainfall (mm)")
    pesticides:  float = Field(..., ge=0,    description="Pesticides used (tonnes)")
    avg_temp:    float = Field(...,           description="Average temperature (°C)")

class YieldResult(BaseModel):
    crop:            str
    area:            str
    year:            int
    predicted_yield: float
    unit:            str
    available_crops: list

@router.post("/predict", response_model=YieldResult)
def predict_yield(data: YieldInput):
    try:
        crop = CROP_MAPPING.get(data.crop, data.crop)
        area = data.area

        if area not in yield_enc_area.classes_:
            area = yield_enc_area.classes_[0]

        if crop not in yield_enc_crop.classes_:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown crop '{crop}'. Available: {yield_meta['available_crops']}"
            )

        area_enc = yield_enc_area.transform([area])[0]
        item_enc = yield_enc_crop.transform([crop])[0]

        input_df = pd.DataFrame(
            [[area_enc, item_enc, data.year,
              data.rainfall, data.pesticides, data.avg_temp]],
            columns=FEATURES
        )

        pred_log   = yield_model.predict(input_df)[0]
        pred_kg_ha = round(float(np.expm1(pred_log) / 10), 2)

        return YieldResult(
            crop=crop,
            area=area,
            year=data.year,
            predicted_yield=pred_kg_ha,
            unit="kg/hectare",
            available_crops=yield_meta["available_crops"]
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/crops")
def list_yield_crops():
    return {
        "available_crops": yield_meta["available_crops"],
        "available_areas": yield_meta["available_areas"]
    }