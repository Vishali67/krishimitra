import numpy as np
import io
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Tuple
from PIL import Image
import tensorflow as tf
from app.services.model_loader import disease_model, disease_classes

router  = APIRouter()
IMG_SIZE = 160

DISEASE_INFO = {
    "healthy": {
        "treatment": "No treatment needed. Plant is healthy.",
        "severity":  "None"
    },
    "Apple___Apple_scab": {
        "treatment": "Apply fungicide (captan or myclobutanil). Remove infected leaves.",
        "severity":  "Moderate"
    },
    "Apple___Black_rot": {
        "treatment": "Prune infected branches. Apply copper-based fungicide.",
        "severity":  "High"
    },
    "Tomato___Late_blight": {
        "treatment": "Apply chlorothalonil or mancozeb. Improve air circulation.",
        "severity":  "High"
    },
    "Tomato___Early_blight": {
        "treatment": "Apply copper fungicide. Remove lower infected leaves.",
        "severity":  "Moderate"
    },
    "Corn_(maize)___Common_rust_": {
        "treatment": "Apply triazole fungicide. Use resistant varieties next season.",
        "severity":  "Moderate"
    },
}

def get_disease_info(disease_name: str):
    for key in DISEASE_INFO:
        if key.lower() in disease_name.lower():
            return DISEASE_INFO[key]
    if "healthy" in disease_name.lower():
        return DISEASE_INFO["healthy"]
    return {
        "treatment": "Consult a local agricultural expert for treatment advice.",
        "severity":  "Unknown"
    }

class DiseaseResult(BaseModel):
    disease:     str
    plant:       str
    confidence:  float
    is_healthy:  bool
    treatment:   str
    severity:    str
    top_3:       List[Tuple[str, float]]

@router.post("/detect", response_model=DiseaseResult)
async def detect_disease(file: UploadFile = File(...)):
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        # Read and preprocess image
        contents = await file.read()
        img      = Image.open(io.BytesIO(contents)).convert("RGB")
        img      = img.resize((IMG_SIZE, IMG_SIZE))
        img_arr  = np.array(img) / 255.0
        img_arr  = np.expand_dims(img_arr, axis=0)

        # Predict
        preds       = disease_model.predict(img_arr, verbose=0)[0]
        top3_idx    = preds.argsort()[-3:][::-1]
        top3        = [
            (disease_classes[str(i)], round(float(preds[i]) * 100, 2))
            for i in top3_idx
        ]

        best_idx    = int(np.argmax(preds))
        best_label  = disease_classes[str(best_idx)]
        confidence  = round(float(preds[best_idx]) * 100, 2)

        # Parse plant name from label (format: Plant___Disease)
        parts      = best_label.split("___")
        plant_name = parts[0].replace("_", " ") if len(parts) > 0 else "Unknown"
        disease_nm = parts[1].replace("_", " ") if len(parts) > 1 else best_label

        is_healthy = "healthy" in best_label.lower()
        info       = get_disease_info(best_label)

        return DiseaseResult(
            disease    = disease_nm,
            plant      = plant_name,
            confidence = confidence,
            is_healthy = is_healthy,
            treatment  = info["treatment"],
            severity   = info["severity"],
            top_3      = top3
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))