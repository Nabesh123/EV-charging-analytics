"""Quick model evaluation script."""
import joblib, numpy as np
from sklearn.metrics import mean_absolute_error, r2_score
import pandas as pd

df = pd.read_csv("ml/dataset/ev_data.csv")
df["traffic_enc"] = df["traffic"].str.lower().map({"low":0,"medium":1,"high":2}).fillna(1)
df["weather_enc"] = df["weather"].str.lower().map({"sunny":0,"clear":0,"cloudy":1,"rainy":2,"hot":3}).fillna(0)
df["efficiency_proxy"] = df["charging_duration"]/(df["power_consumption_kwh"]+0.001)
df["remaining_range"] = (df["available_slots"]*df["efficiency_proxy"]*10 + df["charging_speed"]*0.5).clip(10,600)
FEATURES = ["hour","traffic_enc","weather_enc","vehicles_count","charging_duration",
            "power_consumption_kwh","available_slots","waiting_time","charging_speed",
            "utilization_rate","grid_load"]
X = df[FEATURES].fillna(df[FEATURES].median())
y = df["remaining_range"]
for name, path in [("LR","backend/models/linear_model.pkl"),("XGB","backend/models/xgboost_model.pkl")]:
    try:
        m = joblib.load(path)
        p = m.predict(X[:1000])
        print(f"{name} — MAE:{mean_absolute_error(y[:1000],p):.2f} R²:{r2_score(y[:1000],p):.3f}")
    except Exception as e:
        print(f"{name} not found: {e}")
