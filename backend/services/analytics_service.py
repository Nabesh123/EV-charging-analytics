"""Analytics service — ev_charging_tamilnadu_dataset.csv"""
import pandas as pd, os
DATASET_PATH=os.path.join(os.path.dirname(__file__),"..","..","ml","dataset","ev_data.csv")
_df=None

def _get():
    global _df
    if _df is None:
        _df=pd.read_csv(DATASET_PATH)
        _df["utilization"]=(_df["occupied_ports"]/_df["total_ports"].clip(1)).clip(0,1)
    return _df

def get_infrastructure_insights():
    df=_get()
    st=df.groupby(["station_name","city"]).agg(
        city=("city","first"),operator=("operator","first"),
        avg_util=("utilization","mean"),avg_rating=("user_rating","mean"),
        avg_wait=("avg_wait_time_min","mean"),overload=("overload_flag","mean"),
        avg_demand=("demand_index","mean"),
    ).reset_index(drop=True)
    st["score"]=st["avg_util"]*0.6+st["overload"]*0.4
    high=st.nlargest(5,"score")
    low =st.nsmallest(5,"avg_util")
    city_u=df.groupby("city")["utilization"].mean()
    worst=city_u.idxmax()
    suggestion=(f"Peak load: 08:00–10:00 & 17:00–20:00. "
                f"{worst} has highest avg utilization ({city_u[worst]:.0%}). "
                f"Recommend {int(low['avg_util'].mean()*20)} new fast-chargers "
                f"and dynamic pricing during peak NH-hours to balance Tamil Nadu grid load.")
    return {
        "high_demand_stations":[{"station":r.get("station_name","—") if "station_name" in r else f"#{i}","city":r["city"],"operator":r["operator"],"avg_demand":round(r["score"],3),"avg_rating":round(r["avg_rating"],2)} for i,(_,r) in enumerate(high.iterrows())],
        "low_utilization_stations":[{"city":r["city"],"avg_utilization":round(r["avg_util"]*100,1)} for _,r in low.iterrows()],
        "peak_hour":18,"optimization_suggestion":suggestion,
    }

def get_hourly_demand():
    df=_get()
    return [{"hour":h,"avg_vehicles":round(df[df["hour"]==h]["queue_length"].mean() if len(df[df["hour"]==h]) else 3,1),"avg_demand":round(df[df["hour"]==h]["demand_index"].mean() if len(df[df["hour"]==h]) else 0.5,4)} for h in range(24)]

def get_city_stats():
    df=_get()
    return df.groupby("city").agg(
        total_sessions=("station_name","count"),avg_rating=("user_rating","mean"),
        avg_utilization=("utilization","mean"),avg_wait=("avg_wait_time_min","mean"),
        avg_speed=("charger_power_kw","mean"),overload_rate=("overload_flag","mean"),
        avg_demand=("demand_index","mean"),
    ).reset_index().round(3).to_dict(orient="records")
