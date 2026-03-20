"""
Prediction service — trained on ev_charging_tamilnadu_dataset.csv
"""
import os, warnings
import numpy as np

DRIVING_MODE_FACTOR = {"eco":0.82,"normal":1.0,"sport":1.28}
WEATHER_FACTOR      = {"clear":1.0,"sunny":1.04,"rain":1.18,"rainy":1.18,"cloudy":1.02,"hot":1.12}
TRAFFIC_FACTOR      = {"low":1.0,"medium":1.10,"high":1.28}

MODEL_DIR = os.path.join(os.path.dirname(__file__),"..","models")
_lr=_xgb=_energy=_encoders=None
_loaded=False

def _safe_load(name):
    p=os.path.join(MODEL_DIR,name)
    if not os.path.exists(p): return None
    try:
        import joblib
        with warnings.catch_warnings(): warnings.simplefilter("ignore"); return joblib.load(p)
    except Exception as e: print(f"[pred] {name}: {e}"); return None

def _ensure():
    global _lr,_xgb,_energy,_encoders,_loaded
    if not _loaded:
        _lr=_safe_load("linear_model.pkl"); _xgb=_safe_load("xgboost_model.pkl")
        _energy=_safe_load("energy_lr_model.pkl"); _encoders=_safe_load("encoders.pkl")
        _loaded=True
        print(f"[prediction_service] {sum(x is not None for x in [_lr,_xgb,_energy])}/3 models loaded")

def _adj(params):
    mode=str(params.get("driving_mode","normal")).lower()
    weather=str(params.get("weather","clear")).lower()
    traffic=str(params.get("traffic","medium")).lower()
    return DRIVING_MODE_FACTOR.get(mode,1.0)*WEATHER_FACTOR.get(weather,1.0)*TRAFFIC_FACTOR.get(traffic,1.0)

FEATURE_NAMES = [
    'charger_power_kw','charging_time_min','avg_wait_time_min','energy_delivered_kwh',
    'total_ports','available_ports','occupied_ports','queue_length',
    'hour','day_enc','peak_hour_flag','traffic_density','temperature','rainfall',
    'holiday_flag','sentiment_score','user_rating','demand_index',
    'city_enc','poi_enc','charger_enc','conn_enc','oper_enc',
    'overload_flag','maintenance_flag','delay_flag'
]

CITIES = ["Chennai","Coimbatore","Madurai","Trichy","Salem","Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"]

def _features(params):
    city  = str(params.get("current_location","Chennai"))
    hour  = int(params.get("hour",9))
    traffic_str = str(params.get("traffic","medium")).lower()
    weather_str = str(params.get("weather","clear")).lower()
    pct   = float(params.get("current_charge_pct",60))
    cap   = float(params.get("battery_capacity",60))
    speed = float(params.get("speed",80))

    traffic_d     = {"low":2,"medium":5,"high":8}.get(traffic_str,5)
    temp          = {"clear":30,"sunny":34,"cloudy":25,"rain":22,"rainy":22,"hot":38}.get(weather_str,30)
    rainfall      = {"rain":12.0,"rainy":12.0}.get(weather_str,0.5)
    peak_flag     = 1 if (8<=hour<=10 or 17<=hour<=20) else 0
    holiday_flag  = int(params.get("weekend",0))
    day_enc       = int(params.get("day_of_week",1))

    charger_power = float(params.get("charging_speed_kW",85))
    utilization   = max(0.1,min(1.0,(100-pct)/100))
    total_ports   = 6
    avail_ports   = max(1,int(total_ports*(1-utilization)))
    occ_ports     = total_ports-avail_ports
    wait_time     = int({"low":10,"medium":25,"high":45}.get(traffic_str,25))
    charge_time   = max(10,int(cap*(1-pct/100)/max(charger_power,1)*60))
    energy_del    = round(cap*(pct/100)*0.4+10,1)
    queue_len     = {"low":1,"medium":4,"high":9}.get(traffic_str,4)
    sentiment     = 0.1
    demand_idx    = utilization*0.5+peak_flag*0.3+(traffic_d/10)*0.2
    city_enc      = CITIES.index(city) if city in CITIES else 0
    poi_enc       = 2  # Office default
    charger_enc   = 1  # Fast DC default
    conn_enc      = 1  # CCS default
    oper_enc      = 0  # Tata Power default
    overload      = 1 if utilization>0.85 else 0
    maint_flag    = 0
    delay_flag    = 1 if traffic_d>6 else 0
    rating        = 3.5

    return [
        charger_power,charge_time,wait_time,energy_del,
        total_ports,avail_ports,occ_ports,queue_len,
        hour,day_enc,peak_flag,traffic_d,temp,rainfall,
        holiday_flag,sentiment,rating,demand_idx,
        city_enc,poi_enc,charger_enc,conn_enc,oper_enc,
        overload,maint_flag,delay_flag
    ]

def predict_range(params:dict)->dict:
    _ensure()
    adj   = _adj(params)
    eff   = float(params.get("efficiency",6.5))
    pct   = float(params.get("current_charge_pct",60))
    cap   = float(params.get("battery_capacity",60))
    base  = cap*(pct/100)*eff/adj

    feats = _features(params)

    def _pred(model,lbl):
        if model is None: return base
        try:
            import pandas as pd
            X=pd.DataFrame([feats],columns=FEATURE_NAMES)
            v=float(model.predict(X)[0])/adj
            return max(5.0,min(800.0,v))
        except Exception as e:
            print(f"[{lbl}] {e}"); return base

    lr_r  = _pred(_lr,"LR")
    xgb_r = _pred(_xgb,"GBR")
    final = round(lr_r*0.35+xgb_r*0.65,1)
    e_km  = round(1.0/max(eff/adj,0.1),4)
    return {"linear_regression":round(lr_r,1),"xgboost":round(xgb_r,1),"final_range":final,"energy_per_km_kwh":e_km}
