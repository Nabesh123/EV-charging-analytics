"""Station recommendation — ev_charging_tamilnadu_dataset.csv"""
import pandas as pd, os, warnings
from backend.utils.helpers import haversine_distance, demand_label

STATIONS_PATH=os.path.join(os.path.dirname(__file__),"..","..","data","stations.csv")
_df_cache=None

def _load():
    global _df_cache
    if _df_cache is None:
        try: _df_cache=pd.read_csv(STATIONS_PATH)
        except: _df_cache=pd.DataFrame()
    return _df_cache

def recommend_stations(lat:float,lon:float,demand_index:float=0.5,top_n:int=3,max_dist_km:float=600.0)->list:
    df=_load()
    if df.empty: return []
    results=[]
    for _,row in df.iterrows():
        dist=haversine_distance(lat,lon,row["latitude"],row["longitude"])
        if dist>max_dist_km: continue
        avail=row.get("available_slots",2); total=max(row.get("total_ports",6),1)
        score=(1/max(dist,0.5))*0.30+(avail/total)*0.20+(1-row.get("avg_demand_index",0.5))*0.20+(row.get("avg_rating",3)/5)*0.20+(1/max(row.get("avg_wait_time",30),1))*0.10
        results.append({
            "station_id":int(row["station_id"]),
            "name":row.get("station_name",f"Station {row['station_id']}"),
            "city":row["city"],"operator":row.get("operator",""),
            "latitude":round(row["latitude"],5),"longitude":round(row["longitude"],5),
            "distance_km":round(dist,2),
            "waiting_time":f"{int(row.get('avg_wait_time',25))} min",
            "charger_type":row.get("charger_type","Fast DC"),
            "connector_type":row.get("connector_type","CCS"),
            "availability":f"{int(avail)}/{int(total)} ports",
            "demand_level":demand_label(row.get("avg_demand_index",0.5)),
            "rating":round(row.get("avg_rating",3.0),2),
            "charging_speed":f"{row.get('avg_charger_power',85):.0f} kW",
            "nearby_poi":row.get("nearby_poi",""),
            "_score":score,
        })
    results.sort(key=lambda x:-x["_score"])
    for r in results: r.pop("_score",None)
    return results[:top_n]
