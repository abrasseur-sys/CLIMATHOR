import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

FEATURES = [
    "temperature_2m", "relative_humidity_2m", "surface_pressure",
    "wind_gusts_10m", "precipitation", "cape",
    "delta_presion_3h", "media_movil_temp_72h"
]

df = pd.read_csv("data/clean/historico_limpio.csv")

# División temporal: 80% pasado para entrenar, 20% reciente para evaluar
corte = int(len(df) * 0.8)
train_df, test_df = df.iloc[:corte], df.iloc[corte:]

X_train, X_test = train_df[FEATURES], test_df[FEATURES]

# 1. Modelo de Tormenta Severa
modelo_tormenta = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
modelo_tormenta.fit(X_train, train_df["target_tormenta"])
print("=== Métricas Modelo TORMENTA ===")
print(classification_report(test_df["target_tormenta"], modelo_tormenta.predict(X_test)))

# 2. Modelo de Ola de Calor
modelo_ola_calor = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
modelo_ola_calor.fit(X_train, train_df["target_ola_calor"])
print("=== Métricas Modelo OLA DE CALOR ===")
print(classification_report(test_df["target_ola_calor"], modelo_ola_calor.predict(X_test)))

os.makedirs("models", exist_ok=True)
paquete_modelos = {
    "tormenta": modelo_tormenta,
    "ola_calor": modelo_ola_calor
}
joblib.dump(paquete_modelos, "models/modelo_clima_v1.pkl")
print("Modelos guardados en models/modelo_clima_v1.pkl")