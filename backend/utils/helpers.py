import math
from backend.utils.constants import DEMAND_LEVELS, ROAD_DISTANCES, CITY_COORDS

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371
    phi1,phi2 = math.radians(lat1),math.radians(lat2)
    dphi = math.radians(lat2-lat1)
    dlambda = math.radians(lon2-lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R*2*math.atan2(math.sqrt(a),math.sqrt(1-a))

def road_distance(city1: str, city2: str) -> float:
    """Return real road distance in km between two TN cities."""
    if city1 == city2: return 0.0
    key = (city1, city2)
    if key in ROAD_DISTANCES:
        return float(ROAD_DISTANCES[key])
    # Fallback: 1.35x haversine (typical road factor)
    c1 = CITY_COORDS.get(city1)
    c2 = CITY_COORDS.get(city2)
    if c1 and c2:
        return round(haversine_distance(c1[0],c1[1],c2[0],c2[1]) * 1.35, 1)
    return 200.0

def demand_label(demand_index):
    for (low,high),label in DEMAND_LEVELS.items():
        if low <= demand_index < high: return label
    return "High"

def format_minutes(minutes):
    h = int(minutes // 60)
    m = int(minutes % 60)
    return f"{h}h {m}m" if h else f"{m}m"

def route_waypoints(origin: str, destination: str) -> list:
    """Return intermediate city waypoints for multi-leg TN routes."""
    # Key NH routes in Tamil Nadu
    NH_ROUTES = {
        ("Chennai","Madurai"):   ["Chennai","Villupuram","Trichy","Madurai"],
        ("Chennai","Coimbatore"):["Chennai","Vellore","Salem","Erode","Coimbatore"],
        ("Chennai","Trichy"):    ["Chennai","Vellore","Salem","Trichy"],
        ("Chennai","Salem"):     ["Chennai","Vellore","Salem"],
        ("Chennai","Tirunelveli"):["Chennai","Trichy","Madurai","Tirunelveli"],
        ("Chennai","Thoothukudi"):["Chennai","Trichy","Madurai","Thoothukudi"],
        ("Coimbatore","Madurai"):["Coimbatore","Dindigul","Madurai"],
        ("Coimbatore","Trichy"): ["Coimbatore","Erode","Salem","Trichy"],
        ("Madurai","Tirunelveli"):["Madurai","Tirunelveli"],
        ("Madurai","Thoothukudi"):["Madurai","Thoothukudi"],
        ("Salem","Trichy"):      ["Salem","Trichy"],
    }
    key = (origin, destination)
    rev = (destination, origin)
    if key in NH_ROUTES:   return NH_ROUTES[key]
    if rev in NH_ROUTES:   return list(reversed(NH_ROUTES[rev]))
    return [origin, destination]
