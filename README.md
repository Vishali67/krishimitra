# KrishiMitra 🌾

An AI-powered farmer ecosystem that helps Indian farmers make smarter agricultural decisions through machine learning.

## Live Demo
> Backend: run locally | Frontend: run locally (see setup below)

## Features

| Module | Description | Model | Accuracy |
|--------|-------------|-------|----------|
| Crop Advisor | Recommends best crop based on soil & climate | Ensemble (RF + XGBoost + NB) + SHAP | 99.55% |
| Yield Predictor | Forecasts expected yield before planting | Random Forest Regressor | R² 0.97 |
| Disease Detector | Identifies plant diseases from leaf photos | MobileNetV2 CNN (Transfer Learning) | 99.54% |
| Fertilizer Advisor | Recommends fertilizer based on soil NPK | Random Forest Classifier | 100% |

## Tech Stack

**ML/AI** — Python, Scikit-learn, XGBoost, TensorFlow, Keras, SHAP  
**Backend** — FastAPI, Uvicorn, Pydantic  
**Frontend** — React, Vite, Tailwind CSS, Axios  
**Data** — Kaggle datasets, PlantVillage (87k images)

## Project Structure
krishimitra/
├── backend/          # FastAPI app with 4 ML endpoints
│   └── app/
│       ├── main.py
│       ├── routes/   # crop, disease, fertilizer, yield
│       └── services/ # model loader
├── frontend/         # React PWA
│   └── src/
│       ├── pages/    # Home, CropPage, YieldPage, DiseasePage, FertPage
│       └── api.js    # API service layer
└── ml/
├── notebooks/    # Jupyter training notebooks
└── scripts/      # Training scripts

## Local Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
App available at `http://localhost:5173`

## Datasets Used

| Dataset | Source | Size |
|---------|--------|------|
| Crop Recommendation | Kaggle | 2,200 rows |
| Crop Yield Prediction | Kaggle | 28,242 rows |
| Plant Disease (PlantVillage) | Kaggle | 36,651 images, 20 classes |
| Fertilizer Prediction | Kaggle | 99 rows |

## API Endpoints
POST /api/crop/recommend      — Crop recommendation with SHAP explanation
POST /api/yield/predict       — Yield prediction in kg/hectare
POST /api/disease/detect      — Disease detection from leaf image
POST /api/fertilizer/recommend — Fertilizer recommendation
GET  /docs                    — Interactive Swagger UI

## Research Foundation

Built upon and extending the work of:
- Priyadharshini et al. (ICCMC 2021) — Intelligent Crop Recommendation using ML
- Rakesh et al. (ICACCS 2023) — Crop Recommendation and Prediction System  
- Allam et al. (ASSIC 2024) — Agriculture Crop Recommendation using ML

**Key improvements over prior work:** End-to-end ecosystem, SHAP explainability, CNN disease detection, real-time inference API, mobile-ready React frontend.

## Team

Built as part of a pre-final year project on AI in Agriculture.
