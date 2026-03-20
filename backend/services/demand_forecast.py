"""Demand forecast — trained on ev_charging_tamilnadu_dataset.csv"""
import os, warnings

MODEL_DIR = os.path.join(os.path.dirname(__file__),"..","models")
_dm=None; _loaded=False

def _safe_load(n):
    p=os.path.join(MODEL_DIR,n)
    if not os.path.exists(p): return None
    try:
        import joblib
        with warnings.catch_warnings(): warnings.simplefilter("ignore"); return joblib.load(p)
    except Exception as e: print(f"[demand] {n}: {e}"); return None

def _ensure():
    global _dm,_loaded
    if not _loaded: _dm=_safe_load("demand_model.pkl"); _loaded=True
    
FEATURE_NAMES=['hour','day_enc','peak_hour_flag','traffic_density','demand_index',
               'queue_length','overload_flag','holiday_flag','city_enc','poi_enc',
               'temperature','rainfall']
CITIES=["Chennai","Coimbatore","Madurai","Trichy","Salem","Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"]

def forecast_demand(hour:int,day_of_week:int,traffic:str,
                    utilization:float=0.55,city:str="Chennai")->dict:
    _ensure()
    td    = {"low":2,"medium":5,"high":8}.get(str(traffic).lower(),5)
    peak  = 1 if (8<=hour<=10 or 17<=hour<=20) else 0
    hol   = 1 if day_of_week>=5 else 0
    ovl   = 1 if utilization>0.85 else 0
    ce    = CITIES.index(city) if city in CITIES else 0
    base_demand = utilization*0.5+peak*0.3+(td/10)*0.2
    feats = [hour,day_of_week,peak,td,base_demand,int(td*1.5),ovl,hol,ce,2,30.0,2.0]

    demand_index=base_demand
    if _dm is not None:
        try:
            import pandas as pd
            X=pd.DataFrame([feats],columns=FEATURE_NAMES)
            demand_index=float(_dm.predict(X)[0])
            demand_index=max(0.0,min(1.0,demand_index))
        except Exception as e:
            print(f"[demand] predict: {e}")

    return {
        "expected_vehicles":int(100*demand_index*1.4),
        "demand_index":round(demand_index,4),
        "peak_load":demand_index>=0.6,
    }
