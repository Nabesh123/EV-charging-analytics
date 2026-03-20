from flask import Blueprint, request, jsonify
from backend.services.recommendation_service import recommend_stations
from backend.utils.constants import CITY_COORDS
import pandas as pd, os, math

recommend_bp = Blueprint("recommend", __name__)

STATIONS_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "stations.csv")
_stations_cache = None

def _get_stations():
    global _stations_cache
    if _stations_cache is None:
        try:
            _stations_cache = pd.read_csv(STATIONS_PATH)
            print(f"[stations] loaded {len(_stations_cache):,} rows")
        except Exception as e:
            print(f"[stations] load error: {e}")
            _stations_cache = pd.DataFrame()
    return _stations_cache

@recommend_bp.route("/recommend", methods=["GET"])
def recommend():
    city  = request.args.get("city", "Chennai")
    top_n = int(request.args.get("top_n", 3))
    coords = CITY_COORDS.get(city, (13.08, 80.27))
    stations = recommend_stations(coords[0], coords[1], top_n=top_n)
    return jsonify({"stations": stations, "city": city})

@recommend_bp.route("/stations/all", methods=["GET"])
def all_stations():
    """
    Returns ALL stations (up to limit) with demand/efficiency metadata.
    Used by the map to show full TN coverage with clustering.
    Query params:
      city   — filter by city (optional)
      limit  — max rows returned (default 5000, max 30000)
      thin   — return every Nth row for performance (default 1 = all)
    """
    city  = request.args.get("city",  None)
    limit = min(int(request.args.get("limit", 5000)), 30000)
    thin  = max(int(request.args.get("thin",  1)), 1)

    df = _get_stations()
    if df.empty:
        return jsonify({"stations": [], "count": 0})

    if city:
        df = df[df["city"] == city]

    # Apply thinning
    if thin > 1:
        df = df.iloc[::thin].reset_index(drop=True)

    df = df.head(limit)

    # Build lightweight response (only fields map needs)
    out = []
    for _, r in df.iterrows():
        demand = float(r.get("avg_demand_index", 0.5))
        demand_level = "Low" if demand < 0.4 else ("Medium" if demand < 0.7 else "High")
        out.append({
            "station_id":     int(r.get("station_id", 0)),
            "station_name":   str(r.get("station_name", "")),
            "name":           str(r.get("station_name", "")),
            "city":           str(r.get("city", "")),
            "operator":       str(r.get("operator", "")),
            "latitude":       float(r.get("latitude", 0)),
            "longitude":      float(r.get("longitude", 0)),
            "charger_type":   str(r.get("charger_type", "Fast DC")),
            "connector_type": str(r.get("connector_type", "CCS")),
            "avg_charger_power": round(float(r.get("avg_charger_power", 85)), 1),
            "charging_speed": f"{float(r.get('avg_charger_power', 85)):.0f} kW",
            "total_ports":    int(r.get("total_slots", 6)),
            "available_slots":int(r.get("available_slots", 2)),
            "availability":   f"{int(r.get('available_slots',2))}/{int(r.get('total_slots',6))} ports",
            "avg_wait_time":  round(float(r.get("avg_wait_time", 25)), 1),
            "waiting_time":   f"{int(r.get('avg_wait_time', 25))} min",
            "avg_rating":     round(float(r.get("avg_rating", 3.0)), 2),
            "rating":         round(float(r.get("avg_rating", 3.0)), 2),
            "avg_demand_index": round(demand, 3),
            "demand_level":   demand_level,
            "utilization_rate": round(float(r.get("utilization_rate", 0.5)), 3),
            "nearby_poi":     str(r.get("nearby_poi", "")),
            "overload_rate":  round(float(r.get("overload_rate", 0)), 3),
            "distance_km":    None,
        })

    return jsonify({"stations": out, "count": len(out)})