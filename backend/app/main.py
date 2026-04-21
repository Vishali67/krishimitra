from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import crop, disease, fertilizer, yield_pred

app = FastAPI(
    title="KrishiMitra API",
    description="AI-powered farmer ecosystem — crop recommendation, disease detection, yield prediction, fertilizer advice",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(crop.router,       prefix="/api/crop",       tags=["Crop Recommendation"])
app.include_router(yield_pred.router, prefix="/api/yield",      tags=["Yield Prediction"])
app.include_router(disease.router,    prefix="/api/disease",    tags=["Disease Detection"])
app.include_router(fertilizer.router, prefix="/api/fertilizer", tags=["Fertilizer Advisor"])

@app.get("/", tags=["Health"])
def root():
    return {
        "message": "KrishiMitra API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}