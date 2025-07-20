import os
import mlflow
from dotenv import load_dotenv

# variables d'environnement 
load_dotenv()

# URL serveur MLflow 
mlflow.set_tracking_uri("https://sophiel12-mlflow.hf.space")

# URI du modèle à récupérer 
model_uri = "runs:/d7824732eb604a3ab3a5b8e512c26b0f/model"

# Dossier local où enregistrer le modèle téléchargé
local_path = mlflow.artifacts.download_artifacts(
    artifact_uri=model_uri,
    dst_path="model_local"
)

print(f"Modèle téléchargé dans : {local_path}")

# Charger le modèle pour vérifier que ça fonctionne
loaded_model = mlflow.pyfunc.load_model(local_path)
print("Modèle chargé avec succès et prêt à l’emploi !")
