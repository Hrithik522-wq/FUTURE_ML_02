import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os
import json
from src.utils import clean_text, keyword_classifier, normalize_category, normalize_priority
from src.config import MODELS_DIR, METRICS_PATH
from contextlib import asynccontextmanager

models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading models...")
    try:
        models["tfidf"] = joblib.load(os.path.join(MODELS_DIR, "tfidf_vectorizer.joblib"))
        models["category"] = joblib.load(os.path.join(MODELS_DIR, "category_model.joblib"))
        models["priority"] = joblib.load(os.path.join(MODELS_DIR, "priority_model.joblib"))
        print("Models loaded successfully")
    except Exception as e:
        print(f"CRITICAL ERROR loading models: {e}")
    yield
    models.clear()

app = FastAPI(
    title="Support Ticket Intelligence API",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TicketRequest(BaseModel):
    subject: str
    description: str

@app.post("/api/predict")
async def predict_ticket(request: TicketRequest):
    print(f"PREDICT REQUEST: {request.subject}")
    try:
        if "tfidf" not in models:
            return JSONResponse(status_code=500, content={"error": "Models not ready"})

        full_text = request.subject + " " + request.description
        kw_category = keyword_classifier(full_text)
        
        combined_text = clean_text(request.subject) + " " + clean_text(request.description)
        features = models["tfidf"].transform([combined_text])
        
        pred_prio_raw = models["priority"].predict(features)[0]
        
        if kw_category:
            pred_cat_raw = kw_category
            method = "Keyword Engine"
        else:
            pred_cat_raw = models["category"].predict(features)[0]
            method = "AI Classifier"

        pred_cat = normalize_category(pred_cat_raw)
        pred_prio = normalize_priority(pred_prio_raw)
            
        return {
            "category": pred_cat,
            "priority": pred_prio,
            "method": method,
            "problem_type": request.subject[:40]
        }
    except Exception as e:
        print(f"PREDICT ERROR: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/metrics")
async def get_metrics():
    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, 'r') as f:
            return json.load(f)
    return {"error": "Metrics not found"}

class NoCacheStaticFiles(StaticFiles):
    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response

app.mount("/", NoCacheStaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
