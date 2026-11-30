# CLIMATHOR — Sistema de Alerta Temprana Meteorológica

**Trabajo Final · Cátedra de Diseño de Sistemas**  
**Institución:** Instituto Superior del Profesorado "Dr. Joaquín V. González" (ISP JVG)  
**Año:** 2026  
**Alumna:** Brasseur Agostina  
**Demo Online:** https://abrasseur-sys.github.io/CLIMATHOR/
---

## Descripción del Proyecto

**CLIMATHOR** es una aplicación web de monitoreo y alerta temprana meteorológica diseñada para evaluar en tiempo real el riesgo de **tormentas severas** y **olas de calor** en un tiempo de **6 horas** para cualquier ciudad del mundo.

El sistema combina la ingesta automatizada de datos atmosféricos en vivo con un modelo predictivo dual de aprendizaje automático (*Random Forest*), presentando los resultados en una interfaz web interactiva.

---

## Arquitectura

* **Backend & API REST:** Python, FastAPI, Uvicorn.
* **Ciencia de Datos & Machine Learning:** Scikit-learn (modelo dual `RandomForestClassifier`), Pandas, Joblib.
* **Fuente de Datos Meteorológicos:** Open-Meteo API (datos históricos para entrenamiento y pronóstico horario en tiempo real).
* **Frontend:** HTML5, CSS3 (variables dinámicas para tema claro/oscuro) y JavaScript.
* **Despliegue en la Nube:** Render (API) + GitHub Pages (Interfaz Web).

---

## Funcionalidades Principales

* **Predicción Dual a 6 Horas:** Calcula de forma independiente la probabilidad de ocurrencia de tormentas severas (precipitaciones intensas o ráfagas de viento fuertes) y olas de calor (picos térmicos y acumulación de temperatura de 72 horas).
* **Umbral de Alerta Configurable:** Control deslizante interactivo y modos preestablecidos (*Temprana 40%*, *Estándar 70%*, *Extrema 85%*) que ajustan dinámicamente el disparador de **Alerta Roja**.
* **Geolocalización GPS:** Detección automática de coordenadas desde el navegador.
* **Telemetría de Superficie:** Visualización en tiempo real de temperatura, humedad relativa, presión atmosférica, ráfagas de viento y precipitación.
* **Herramientas de Usuario:** Conversor instantáneo de unidades (`°C · km/h` a `°F · mph`), historial local de ciudades consultadas, modo claro/oscuro y actualización automática opcional.

---

## Estructura del Proyecto

```text
climathor/
├── data/
│   └── clean/              # Datasets procesados para entrenamiento
├── models/
│   └── modelo_clima_v1.pkl # Modelos Random Forest entrenados y serializados
├── api.py                  # Servidor FastAPI y endpoints de monitoreo
├── ingesta.py              # Descarga, limpieza e ingeniería de características
├── entrenamiento.py        # Entrenamiento y validación del modelo dual
├── index.html              # Interfaz de usuario
├── styles.css              # Hoja de estilos
└── requi.txt               # Dependencias de Python

## Ejecución Local e Instalación

Para ejecutar **CLIMATHOR** de manera local en otra computadora, primero se debe clonar el repositorio y abrir una terminal en la carpeta raíz del proyecto. Se recomienda crear y activar un entorno virtual de Python (`python -m venv venv` y luego `.\venv\Scripts\activate` en Windows) para aislar las librerías del sistema; cabe aclarar que la carpeta `venv/` se encuentra excluida del repositorio mediante `.gitignore` debido a su peso, por lo que cada usuario debe generar su propio entorno limpio al descargar el proyecto.

Una vez activado el entorno virtual, se instalan todas las dependencias necesarias ejecutando `pip install -r requi.txt` (si se utiliza Python 3.15 en Windows, puede agregarse el parámetro `--no-compile` para agilizar la instalación). Con los paquetes listos, se inicia el servidor local de la API mediante el comando `uvicorn api:app --reload`, lo que habilitará el servicio en `http://127.0.0.1:8000`.

Finalmente, con el servidor en ejecución, basta con abrir el archivo `index.html` directamente en cualquier navegador web para comenzar a realizar consultas meteorológicas en tiempo real. Si en algún momento se desea reentrenar los modelos predictivos desde cero con nuevos datos históricos, se deben ejecutar en orden los scripts `python ingesta.py` y `python entrenamiento.py` antes de volver a levantar el servidor.
