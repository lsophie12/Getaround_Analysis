from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import mlflow.pyfunc
import os
import uvicorn

DEFAULT_PORT = int(os.getenv("DEFAULT_PORT", 7860))

app = FastAPI(
    title="API Getaround Pricing",
    description = """
    Obtenir la prédiction du prix selon les caractéristiques du véhicule.  
    
    Valeurs possibles pour les champs :
    - model_key : Citroën, Renault, BMW, Peugeot, Audi, Nissan, Mitsubishi, Mercedes, Volkswagen, Luxe, Toyota, SEAT, Subaru, Opel, PGO, Other
    - fuel : diesel, petrol, elec
    - paint_color : other, green, orange
    - car_type : classic, sport, subcompact
    """,
    version="1.0"
)

# Chargement du modèle local
MODEL_PATH = "model_local/model"
model = mlflow.pyfunc.load_model(MODEL_PATH)
print("Modèle chargé avec succès depuis", MODEL_PATH)

class PredictionFeatures(BaseModel):
    model_key: str
    mileage: float
    engine_power: float
    fuel: str
    paint_color: str
    car_type: str
    private_parking_available: bool
    has_gps: bool
    has_air_conditioning: bool
    automatic_car: bool
    has_getaround_connect: bool
    has_speed_regulator: bool
    winter_tires: bool

    class Config:
        json_schema_extra = {
            "example": {
                "model_key": "Renault",
                "mileage": 75000,
                "engine_power": 110,
                "fuel": "diesel",
                "paint_color": "other",
                "car_type": "classic",
                "private_parking_available": True,
                "has_gps": True,
                "has_air_conditioning": True,
                "automatic_car": True,
                "has_getaround_connect": True,
                "has_speed_regulator": True,
                "winter_tires": False
            }
        }

@app.get("/")
async def root():
    """
    Point de terminaison de bienvenue.
    - **Méthode HTTP** : GET
    - **Sortie** : Message de bienvenue.
    """
    return {"message": "Bienvenue sur l'API Getaround"}

@app.post("/predict")
async def predict(features: PredictionFeatures):
    """
    Point de terminaison pour obtenir une prédiction de prix.
    - **Méthode HTTP** : POST
    - **Entrée** : Caractéristiques du véhicule.
    - **Sortie** : Prix estimé du véhicule.
    """
    df = pd.DataFrame([features.model_dump()])
    prediction = model.predict(df)
    return {"prix_estime": float(prediction[0])}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=DEFAULT_PORT)
