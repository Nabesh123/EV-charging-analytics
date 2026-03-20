import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEBUG = os.getenv("DEBUG", "True") == "True"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5000))
    DATASET_PATH = os.getenv("DATASET_PATH", "ml/dataset/ev_data.csv")
    MODEL_DIR = os.getenv("MODEL_DIR", "backend/models")
    MIN_BATTERY_THRESHOLD = 10  # percent
    DEFAULT_EFFICIENCY = 6.5    # km/kWh

    # Driving mode energy multipliers
    DRIVING_MODE_FACTOR = {
        "eco": 0.85,
        "normal": 1.0,
        "sport": 1.25,
    }
    # Weather energy multipliers
    WEATHER_FACTOR = {
        "clear": 1.0,
        "sunny": 1.05,
        "rain": 1.15,
        "rainy": 1.15,
        "cloudy": 1.02,
        "hot": 1.10,
    }
    # Traffic energy multipliers
    TRAFFIC_FACTOR = {
        "low": 1.0,
        "medium": 1.10,
        "high": 1.25,
    }
