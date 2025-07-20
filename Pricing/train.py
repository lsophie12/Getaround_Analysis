import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.metrics import r2_score
import mlflow

from dotenv import load_dotenv

load_dotenv()

def main():

    # URL de suivi
    MLFLOW_SERVER_URI = 'https://sophiel12-mlflow.hf.space'
    
    mlflow.set_tracking_uri(MLFLOW_SERVER_URI)

    # data
    pricing = pd.read_csv('get_around_pricing_project.csv', index_col=0)
    pricing = pricing[pricing['rental_price_per_day'].between(56, 310)]
    pricing = pricing[pricing['mileage'].between(0,282959)]
    pricing = pricing[pricing['engine_power'].between(70,400)]
    pricing['model_key'] = pricing['model_key'].replace(["Maserati", "Ferrari", "Porsche", "Lamborghini"], "Luxe")
    list_other = pricing['model_key'].value_counts()[pricing['model_key'].value_counts() < 10].index
    pricing['model_key'] = pricing['model_key'].replace( list_other, "Other")
    pricing.loc[pricing['fuel'].isin(['hybrid_petrol', 'electro']), 'fuel'] = 'elec'
    pricing['paint_color'] = pricing['paint_color'].where(pricing['paint_color'].isin(['orange', 'green']), 'other')
    mapping = {
        'estate': 'classic',
        'sedan': 'classic',
        'hatchback': 'classic',
        'van': 'classic',
        'coupe': 'sport',
        'convertible': 'sport',
        'suv' : 'sport',
        'subcompact' : 'subcompact'
    }
    pricing['car_type'] = pricing['car_type'].map(mapping)


    X = pricing[[ 'model_key', 'mileage', 'engine_power', 'fuel', 'paint_color',
        'car_type', 'private_parking_available', 'has_gps',
        'has_air_conditioning', 'automatic_car', 'has_getaround_connect',
        'has_speed_regulator', 'winter_tires']]
    y = pricing['rental_price_per_day']

    # Division en ensembles d'entraînement et de test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Identification des colonnes numériques et catégoriques
    num_features = X.select_dtypes(include=["float64", "int64"]).columns
    cat_features = X.select_dtypes(include=["object", "category"]).columns
    bool_features =X.select_dtypes(include=["bool"]).columns

    # Pipeline pour les colonnes numériques
    num_transformer = Pipeline(steps=[
        ("scaler", StandardScaler())
    ])

    # Pipeline pour les colonnes catégoriques
    cat_transformer = Pipeline(steps=[
        ("onehot", OneHotEncoder(drop="first")) 
    ])

    # Preprocessing
    preprocessor = ColumnTransformer(transformers=[
        ("num", num_transformer, num_features),
        ("cat", cat_transformer, cat_features),
        ("bool", "passthrough", bool_features)  
    ])


    # Modèles à tester
    models = {
        "LinearRegression" : LinearRegression(),
        "Ridge": Ridge(alpha=5),
        "Lasso": Lasso(alpha=5),
    }

    # Boucle d'entraînement pour chaque modèle
    for name, model in models.items():
        with mlflow.start_run(run_name=name):
            mlflow.log_param("model", name)
            params = model.get_params()
            for param_name, param_value in params.items():
                mlflow.log_param(param_name, param_value)

            # Pipeline = préprocessing + modèle
            pipeline = Pipeline(steps=[
                ("preprocessing", preprocessor),
                ("model", model)
            ])

            pipeline.fit(X_train, y_train)
            y_pred = pipeline.predict(X_test)
            r2 = r2_score(y_test, y_pred)

            mlflow.log_metric("r2_score", r2)
            mlflow.sklearn.log_model(pipeline, "model")
            
            importances = pipeline.named_steps["model"].coef_
            feature_names = pipeline.named_steps["preprocessing"].get_feature_names_out()
            importance_dict = dict(zip(feature_names, importances))
            for name, val in importance_dict.items():
                mlflow.log_metric(f"coef_{name}", val)

            print(f"{name} - R2: {r2:.4f}")

if __name__ == "__main__":
    main()