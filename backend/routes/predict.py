from flask import Blueprint, request, jsonify
from backend.services.prediction_service import predict_range
from backend.services.demand_forecast import forecast_demand
from backend.services.recommendation_service import recommend_stations
from backend.services.route_service import compute_route
from backend.services.analytics_service import get_infrastructure_insights
from backend.utils.constants import CITY_COORDS
from backend.utils.helpers import road_distance
import datetime

predict_bp = Blueprint("predict",__name__)

@predict_bp.route("/predict",methods=["POST"])
def predict():
    data=request.get_json(force=True)
    try:
        rp=predict_range(data)
        orig=str(data.get("current_location","Chennai"))
        dest=str(data.get("destination","Madurai"))
        oc=CITY_COORDS.get(orig,(13.08,80.27))
        dc=CITY_COORDS.get(dest,(9.93,78.12))
        now=datetime.datetime.now()
        hour=int(data.get("hour",now.hour))
        dow=int(data.get("day_of_week",now.weekday()))
        traffic=data.get("traffic","medium")
        pct=float(data.get("current_charge_pct",60))
        util=max(0.1,min(1.0,(100-pct)/100))
        demand=forecast_demand(hour,dow,traffic,util,orig)
        stations=recommend_stations(oc[0],oc[1],demand["demand_index"])
        route=compute_route(oc[0],oc[1],dc[0],dc[1],rp["final_range"],pct,float(data.get("battery_capacity",60)),stations,orig,dest)
        dist=route["distance_km"]
        energy=dist*rp["energy_per_km_kwh"]
        price=15.0
        if stations:
            try: price=float(stations[0].get("charging_speed","85 kW").replace(" kW","") or 85)
            except: pass
        price=15.0  # use fixed TN rate
        cost=round(energy*price,2)
        infra=get_infrastructure_insights()
        return jsonify({
            "range_prediction":{"linear_regression":rp["linear_regression"],"xgboost":rp["xgboost"],"final_range":rp["final_range"]},
            "energy_consumption":rp["energy_per_km_kwh"],
            "can_reach_destination":route["can_reach"],
            "demand_forecast":{"expected_vehicles":demand["expected_vehicles"],"demand_index":demand["demand_index"],"peak_load":demand["peak_load"]},
            "recommended_stations":stations,
            "route_summary":{"distance":f"{dist} km","estimated_time":route["estimated_time"],"battery_on_arrival":f"{route['battery_on_arrival']}%","can_reach":route["can_reach"],"waypoints":route.get("waypoints",[])},
            "charging_plan":route["charging_plan"],
            "cost_analysis":{"energy_kwh":round(energy,2),"price_per_kwh":price,"charging_cost":f"₹{cost:,.2f}","total_trip_cost":f"₹{cost:,.2f}"},
            "infrastructure_insights":infra,
        })
    except Exception as e:
        import traceback
        return jsonify({"error":str(e),"trace":traceback.format_exc()}),500
