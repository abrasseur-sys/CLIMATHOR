import joblib
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ingesta import descargar_datos, limpiar_y_transformar

app = FastAPI(title="Sistema de Alerta Temprana Climática")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

modelos = joblib.load("models/modelo_clima_v1.pkl")

FEATURES = [
    "temperature_2m", "relative_humidity_2m", "surface_pressure",
    "wind_gusts_10m", "precipitation", "cape",
    "delta_presion_3h", "media_movil_temp_72h"
]

def obtener_coordenadas(ciudad: str):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    resp = requests.get(
        geo_url,
        params={"name": ciudad, "count": 1, "language": "es"},
        timeout=10
    )
    resp.raise_for_status()
    datos = resp.json()

    if not datos.get("results"):
        raise HTTPException(status_code=404, detail=f"No se encontró la ciudad '{ciudad}'")

    lugar = datos["results"][0]
    nombre_completo = f"{lugar['name']}, {lugar.get('country', '')}".strip(", ")
    return lugar["latitude"], lugar["longitude"], nombre_completo

@app.get("/")
@app.get("/ping")
def mantener_activo():
    return {"status": "online", "servicio": "CLIMATHOR"}

@app.get("/monitorear")
def ejecutar_ciclo_monitoreo(ciudad: str = "Buenos Aires", umbral: float = 0.70):
    lat, lon, nombre_ubicacion = obtener_coordenadas(ciudad)

    crudo = descargar_datos(modo="FORECAST", lat=lat, lon=lon)
    limpio = limpiar_y_transformar(crudo, es_entrenamiento=False)
    ultima_hora = limpio.iloc[[-1]]

    prob_tormenta = float(modelos["tormenta"].predict_proba(ultima_hora[FEATURES])[0][1])
    prob_ola_calor = float(modelos["ola_calor"].predict_proba(ultima_hora[FEATURES])[0][1])
    prob_maxima = max(prob_tormenta, prob_ola_calor)

    alerta = prob_maxima >= umbral
    nivel = "ROJA" if alerta else ("AMARILLA" if prob_maxima >= 0.30 else "NORMAL")

    eventos = []
    if prob_tormenta >= 0.30:
        eventos.append("Tormenta Severa")
    if prob_ola_calor >= 0.30:
        eventos.append("Ola de Calor")
    fenomeno_alerta = " y ".join(eventos) if eventos else "Sin riesgo significativo"

    fila = ultima_hora.iloc[0]
    return {
        "ubicacion": nombre_ubicacion,
        "coordenadas": {"lat": lat, "lon": lon},
        "fecha_evaluada": str(fila["time"]),
        "probabilidad_tormenta": round(prob_tormenta, 4),
        "probabilidad_ola_calor": round(prob_ola_calor, 4),
        "umbral_configurado": umbral,
        "alerta_disparada": alerta,
        "nivel": nivel,
        "fenomeno_alerta": fenomeno_alerta,
        "datos_actuales": {
            "temperatura": float(fila["temperature_2m"]),
            "humedad": float(fila["relative_humidity_2m"]),
            "presion": float(fila["surface_pressure"]),
            "rafagas_viento": float(fila["wind_gusts_10m"]),
            "precipitacion": float(fila["precipitation"])
        }
    }
