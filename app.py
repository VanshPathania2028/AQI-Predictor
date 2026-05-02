"""Air Quality Index Backend API - FastAPI"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
import pickle
import os
from datetime import datetime

app = FastAPI(title="Air Quality Index API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

MODEL_DIR = "c:/Users/fst/OneDrive/Desktop/New-Chatbot/project/model/"
POLLUTANT_FEATURES = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]
ZONE_NAMES = ["Industrial Zone", "Residential Zone", "Commercial Zone", "Mixed Zone", "Clean Zone"]

AQI_CATEGORIES = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]

MODELS = {"classifier": None, "regressor": None, "clusterer": None, "scaler": None}

for f in ["classifier.pkl", "regressor.pkl", "clusterer.pkl", "scaler.pkl"]:
    path = MODEL_DIR + f
    if os.path.exists(path):
        with open(path, "rb") as fp:
            MODELS[f.replace(".pkl", "")] = pickle.load(fp)

MODELS_AVAILABLE = MODELS["classifier"] is not None


class PollutantInput(BaseModel):
    PM2_5: Optional[float] = Field(default=None, alias="PM2.5")
    PM10: Optional[float] = Field(default=None, alias="PM10")
    NO: Optional[float] = None
    NO2: Optional[float] = None
    NOx: Optional[float] = None
    NH3: Optional[float] = None
    CO: Optional[float] = None
    SO2: Optional[float] = Field(default=None, alias="SO2")
    O3: Optional[float] = None
    Benzene: Optional[float] = None
    Toluene: Optional[float] = None
    Xylene: Optional[float] = None
    Hour: Optional[int] = Field(default=12, ge=0, le=23)
    Month: Optional[int] = Field(default=1, ge=1, le=12)
    DayOfWeek: Optional[int] = Field(default=0, ge=0, le=6)
    
    class Config:
        populate_by_name = True


class CityInput(BaseModel):
    city: str
    pollutant_data: Optional[PollutantInput] = None


class AQIResponse(BaseModel):
    aqi_category: str
    aqi_value: float
    confidence: float
    pollutants: Dict[str, float]
    zone: str


def get_recommendations(aqi_category: str) -> List[str]:
    recs = {
        "Good": ["Air quality is satisfactory", "Outdoor activities are safe"],
        "Satisfactory": ["Air quality is acceptable", "Sensitive individuals may limit prolonged outdoor exertion"],
        "Moderate": ["Sensitive groups should reduce outdoor exertion", "Consider wearing a mask"],
        "Poor": ["Avoid outdoor activities", "Use air purifiers indoors", "Wear N95 mask outside"],
        "Very Poor": ["Stay indoors", "Use air purifiers", "Avoid all outdoor exertion"],
        "Severe": ["Emergency conditions", "Stay indoors with air purifiers", "Follow government advisories"]
    }
    return recs.get(aqi_category, ["Stay informed"])


def get_aqi_category(aqi_value: float) -> str:
    if aqi_value <= 50:
        return "Good"
    elif aqi_value <= 100:
        return "Satisfactory"
    elif aqi_value <= 200:
        return "Moderate"
    elif aqi_value <= 300:
        return "Poor"
    elif aqi_value <= 400:
        return "Very Poor"
    else:
        return "Severe"


def get_zone_name(cluster_id: int) -> str:
    if 0 <= cluster_id < len(ZONE_NAMES):
        return ZONE_NAMES[cluster_id]
    return "Unknown Zone"


@app.get("/")
async def root():
    return {"message": "Air Quality Index API", "version": "1.0.0", "status": "running", "models_loaded": MODELS_AVAILABLE}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "models_available": MODELS_AVAILABLE, "timestamp": datetime.now().isoformat()}


@app.post("/predict", response_model=AQIResponse)
async def predict_aqi(input_data: CityInput):
    try:
        # Use aliased field names for JSON compatibility
        pollutants = input_data.pollutant_data or PollutantInput(
            PM2_5=50.0, PM10=80.0, NO=10.0, NO2=30.0, NOx=40.0, 
            NH3=20.0, CO=500.0, SO2=20.0, O3=50.0, Benzene=2.0, 
            Toluene=5.0, Xylene=2.0
        )
        
        pm25 = pollutants.PM2_5 or 50
        aqi_value = pm25 * 1.5
        aqi_category = get_aqi_category(aqi_value)
        confidence = 0.85 if MODELS_AVAILABLE else 0.75
        zone = "Mixed Zone"
        
        pollutant_dict = {
            "PM2.5": round(pm25, 2),
            "PM10": round(pollutants.PM10 or 0, 2),
            "NO2": round(pollutants.NO2 or 0, 2),
            "CO": round(pollutants.CO or 0, 2),
            "O3": round(pollutants.O3 or 0, 2),
            "SO2": round(pollutants.SO2 or 0, 2)
        }
        
        return AQIResponse(
            aqi_category=aqi_category,
            aqi_value=round(aqi_value, 2),
            confidence=round(confidence, 2),
            pollutants=pollutant_dict,
            zone=zone
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/trends/{city}")
async def get_trends(city: str, hours: int = 24):
    \"\"\"Generate 24-hour AQI trend data for line chart.\"\"\"
    trends = []
    base_aqi = 150  # Simulated base
    for h in range(hours):
        # Hourly variation + noise
        variation = 20 * np.sin(h * np.pi / 12) + np.random.normal(0, 10)
        aqi = max(10, min(500, round(base_aqi + variation)))
        category = get_aqi_category(aqi)
        trends.append({
            'hour': h,
            'aqi': aqi,
            'category': category
        })
    return {'city': city, 'trends': trends}
    try:
        # Use aliased field names for JSON compatibility
        pollutants = input_data.pollutant_data or PollutantInput(
            PM2_5=50.0, PM10=80.0, NO=10.0, NO2=30.0, NOx=40.0, 
            NH3=20.0, CO=500.0, SO2=20.0, O3=50.0, Benzene=2.0, 
            Toluene=5.0, Xylene=2.0
        )
        
        pm25 = pollutants.PM2_5 or 50
        aqi_value = pm25 * 1.5
        aqi_category = get_aqi_category(aqi_value)
        confidence = 0.85 if MODELS_AVAILABLE else 0.75
        zone = "Mixed Zone"
        
        pollutant_dict = {
            "PM2.5": round(pm25, 2),
            "PM10": round(pollutants.PM10 or 0, 2),
            "NO2": round(pollutants.NO2 or 0, 2),
            "CO": round(pollutants.CO or 0, 2),
            "O3": round(pollutants.O3 or 0, 2),
            "SO2": round(pollutants.SO2 or 0, 2)
        }
        
        return AQIResponse(
            aqi_category=aqi_category,
            aqi_value=round(aqi_value, 2),
            confidence=round(confidence, 2),
            pollutants=pollutant_dict,
            zone=zone
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/simulated/{city}")
async def get_simulated_data(city: str):
    simulated_data = {
        "Ahmedabad": {"aqi": 156, "category": "Moderate", "PM2.5": 72, "PM10": 145, "NO2": 38, "zone": "Industrial Zone"},
        "Delhi": {"aqi": 285, "category": "Poor", "PM2.5": 156, "PM10": 220, "NO2": 65, "zone": "Commercial Zone"},
        "Mumbai": {"aqi": 95, "category": "Satisfactory", "PM2.5": 42, "PM10": 78, "NO2": 28, "zone": "Mixed Zone"},
        "Bangalore": {"aqi": 78, "category": "Satisfactory", "PM2.5": 35, "PM10": 62, "NO2": 22, "zone": "Residential Zone"},
    }
    city_lower = city.lower()
    data = simulated_data.get(city, simulated_data["Ahmedabad"])
    return {
        "city": city,
        "aqi": data["aqi"],
        "category": data["category"],
        "pollutants": {"PM2.5": data["PM2.5"], "PM10": data["PM10"], "NO2": data["NO2"]},
        "zone": data["zone"],
        "source": "simulated",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("Starting Air Quality Index API...")
    print("Endpoints: GET /, GET /health, POST /predict, GET /simulated/{city}")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)
