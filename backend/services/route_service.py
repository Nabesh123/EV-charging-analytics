"""Route service — uses real Tamil Nadu road distances and NH waypoints."""
from backend.utils.helpers import road_distance, format_minutes, route_waypoints, haversine_distance
from backend.utils.constants import CITY_COORDS

AVG_SPEED_KMH = 55  # realistic TN highway speed

def compute_route(origin_lat,origin_lon,dest_lat,dest_lon,
                  final_range_km,current_charge_pct,battery_cap_kwh,
                  recommended_stations,
                  origin_city="",dest_city=""):

    # Use road distance if cities are known, else haversine×1.35
    if origin_city and dest_city:
        distance_km = road_distance(origin_city, dest_city)
    else:
        distance_km = round(haversine_distance(origin_lat,origin_lon,dest_lat,dest_lon)*1.35,1)

    travel_min = (distance_km / AVG_SPEED_KMH) * 60
    # Energy used: proportional to distance vs max range
    battery_used_pct = min(95, (distance_km / max(final_range_km,1)) * current_charge_pct)
    battery_on_arrival = max(0.0, current_charge_pct - battery_used_pct)
    can_reach = battery_on_arrival >= 10.0

    charging_plan = {"required":False,"optimal_stop":None,"charging_time":"0 min","charge_to":"—"}

    if not can_reach and recommended_stations:
        stop = recommended_stations[0]
        # Find an en-route stop if possible
        for s in recommended_stations:
            sc = CITY_COORDS.get(s.get("city",""), None)
            if sc:
                d_to_stop = road_distance(origin_city, s.get("city","")) if origin_city else haversine_distance(origin_lat,origin_lon,sc[0],sc[1])*1.35
                if d_to_stop < final_range_km * 0.8:
                    stop = s; break

        speed_kw    = float(str(stop.get("charging_speed","85")).replace(" kW","") or 85)
        kwh_needed  = battery_cap_kwh * (0.80 - max(0, battery_on_arrival/100))
        charge_min  = max(15, (kwh_needed / max(speed_kw,1)) * 60)
        charging_plan = {
            "required":True,
            "optimal_stop":stop["name"],
            "optimal_stop_city":stop.get("city",""),
            "charging_time":format_minutes(charge_min),
            "charge_to":"80%",
            "charger_type":stop.get("charger_type","Fast DC"),
        }
        battery_on_arrival = min(80.0, battery_on_arrival + 55)

    # Build waypoints for map
    waypoints = route_waypoints(origin_city, dest_city) if origin_city and dest_city else [origin_city, dest_city]

    return {
        "distance_km":round(distance_km,1),
        "estimated_time":format_minutes(travel_min),
        "battery_on_arrival":round(battery_on_arrival,1),
        "can_reach":can_reach,
        "charging_plan":charging_plan,
        "waypoints":waypoints,
    }
