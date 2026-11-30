import requests
import pandas as pd

HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "surface_pressure",
    "wind_gusts_10m",
    "precipitation",
    "cape"
]

def descargar_datos(modo: str = "HISTORICO", lat: float = -34.6037, lon: float = -58.3816) -> pd.DataFrame:
    if modo.upper() == "HISTORICO":
        url = "https://archive-api.open-meteo.com/v1/archive"
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": "2021-01-01",
            "end_date": "2025-12-31",
            "hourly": ",".join(HOURLY_VARS),
            "timezone": "auto"
        }
    else:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ",".join(HOURLY_VARS),
            "past_days": 4,
            "forecast_days": 1,
            "timezone": "auto"
        }

    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    # Filtrar hasta la hora local actual de la ciudad consultada
    if modo.upper() != "HISTORICO":
        offset = data.get("utc_offset_seconds", 0)
        ahora_local = pd.Timestamp.now("UTC").tz_localize(None) + pd.Timedelta(seconds=offset)
        df = df[df["time"] <= ahora_local].reset_index(drop=True)

    return df


def limpiar_y_transformar(df: pd.DataFrame, es_entrenamiento: bool = False) -> pd.DataFrame:
    df = df.copy().sort_values("time").reset_index(drop=True)

    # Rellenar posibles valores faltantes
    for col in HOURLY_VARS:
        df[col] = pd.to_numeric(df[col], errors="coerce").ffill().bfill().fillna(0.0)

    # Variables derivadas de tendencia
    df["delta_presion_3h"] = df["surface_pressure"].diff(3).fillna(0.0)
    df["media_movil_temp_72h"] = df["temperature_2m"].rolling(window=72, min_periods=1).mean()

    if es_entrenamiento:
        # Nuevos criterios más sensibles para las próximas 6 horas
        lluvia_6h = df["precipitation"].rolling(6).max().shift(-6)
        rafagas_6h = df["wind_gusts_10m"].rolling(6).max().shift(-6)
        temp_6h = df["temperature_2m"].rolling(6).max().shift(-6)

        # Tormenta: lluvia >= 5 mm/h (antes 15) o ráfagas >= 40 km/h (antes 60)
        cond_tormenta = (lluvia_6h >= 5.0) | (rafagas_6h >= 40.0)

        # Ola de calor: >= 31 °C (antes 35) o >= 29 °C tras 72h calurosas (>= 25 °C)
        cond_calor = (temp_6h >= 31.0) | ((temp_6h >= 29.0) & (df["media_movil_temp_72h"] >= 25.0))

        df["target_tormenta"] = cond_tormenta.astype(int)
        df["target_ola_calor"] = cond_calor.astype(int)

        # Eliminar las últimas 6 filas sin ventana futura completa
        df = df.iloc[:-6].reset_index(drop=True)

    return df

if __name__ == "__main__":
    crudo = descargar_datos(modo="HISTORICO")
    limpio = limpiar_y_transformar(crudo, es_entrenamiento=True)
    limpio.to_csv("data/clean/datos_entrenamiento.csv", index=False)
    print(f"Dataset actualizado: {len(limpio)} filas.")
    print(f"Eventos de tormenta detectados: {limpio['target_tormenta'].sum()}")
    print(f"Eventos de calor detectados: {limpio['target_ola_calor'].sum()}")