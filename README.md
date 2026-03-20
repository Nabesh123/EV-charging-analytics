# ⚡ EV Charge IQ — Tamil Nadu Smart Charging Analytics

Full-stack EV charging analytics platform trained on **ev_charging_tamilnadu_dataset.csv**
30,000 records · 35 features · 10 Tamil Nadu cities

---

## 🚀 Quick Start

```powershell
# 1. Copy dataset to ml/dataset/
copy C:\Users\<you>\Downloads\ev_charging_tamilnadu_dataset.csv ml\dataset\ev_data.csv

# 2. One-shot setup (installs deps + trains models)
python setup.py

# 3. Start backend
python backend\app.py

# 4. Open frontend\index.html in browser
```

---

## 🗺 Tamil Nadu Cities (Real Coordinates)

| City | Lat | Lon |
|------|-----|-----|
| Chennai | 13.0827 | 80.2707 |
| Coimbatore | 11.0168 | 76.9558 |
| Madurai | 9.9252 | 78.1198 |
| Trichy | 10.7905 | 78.7047 |
| Salem | 11.6643 | 78.1460 |
| Erode | 11.3410 | 77.7172 |
| Vellore | 12.9165 | 79.1325 |
| Tirunelveli | 8.7139 | 77.7567 |
| Thoothukudi | 8.7642 | 78.1348 |
| Dindigul | 10.3673 | 77.9803 |

## 🛣 Real NH Road Routes

- Chennai → Madurai: NH-38 via Trichy (462 km)
- Chennai → Coimbatore: NH-48 via Vellore–Salem–Erode (500 km)
- Chennai → Trichy: NH-38 via Vellore–Salem (330 km)
- Coimbatore → Madurai: via Dindigul (210 km)

---

## 🧠 ML Models (5 trained, pre-built .pkl included)

| Model | File | Score |
|-------|------|-------|
| Linear Regression | linear_model.pkl | R² = 0.82 |
| Gradient Boosting | xgboost_model.pkl | R² = 0.99 |
| Demand Forecast | demand_model.pkl | R² = 1.00 |
| Rating Predictor | rating_model.pkl | — |
| Energy Model | energy_lr_model.pkl | — |

## 📡 API

| Endpoint | Method |
|----------|--------|
| POST /api/predict | Full trip analysis |
| GET /api/recommend?city=Chennai | Top stations |
| GET /api/analytics/hourly | Hourly demand |
| GET /api/analytics/cities | 10-city stats |
| GET /api/health | Health check |
