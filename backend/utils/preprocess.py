import pandas as pd
import numpy as np

def encode_categoricals(df):
    df = df.copy()
    for col in ["traffic", "weather"]:
        if col in df.columns:
            df[col] = df[col].str.lower()
    traffic_map = {"low": 0, "medium": 1, "high": 2}
    weather_map = {"sunny": 0, "clear": 0, "cloudy": 1, "rainy": 2, "rain": 2, "hot": 3}
    df["traffic_enc"] = df.get("traffic", pd.Series(["low"]*len(df))).map(traffic_map).fillna(0)
    df["weather_enc"] = df.get("weather", pd.Series(["clear"]*len(df))).map(weather_map).fillna(0)
    return df

def build_range_features(row: dict) -> list:
    traffic_map = {"low": 0, "medium": 1, "high": 2}
    weather_map = {"sunny": 0, "clear": 0, "cloudy": 1, "rainy": 2, "rain": 2, "hot": 3}
    mode_map = {"eco": 0, "normal": 1, "sport": 2}
    return [
        float(row.get("speed", 60)),
        float(row.get("battery_capacity", 60)),
        float(row.get("current_charge_pct", 50)),
        float(row.get("remaining_power_kwh", 30)),
        float(row.get("efficiency", 6.5)),
        traffic_map.get(str(row.get("traffic", "low")).lower(), 0),
        weather_map.get(str(row.get("weather", "clear")).lower(), 0),
        mode_map.get(str(row.get("driving_mode", "normal")).lower(), 1),
        int(row.get("hour", 12)),
        int(row.get("weekend", 0)),
    ]

def build_demand_features(hour, day_of_week, traffic, vehicles_count=100, utilization_rate=50):
    traffic_map = {"low": 0, "medium": 1, "high": 2}
    return [
        int(hour),
        int(day_of_week),
        traffic_map.get(str(traffic).lower(), 1),
        float(vehicles_count),
        float(utilization_rate),
    ]
