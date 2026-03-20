# Tamil Nadu cities with REAL coordinates
CITIES = [
    "Chennai","Coimbatore","Madurai","Trichy","Salem",
    "Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"
]

CITY_COORDS = {
    "Chennai":    (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Madurai":    (9.9252,  78.1198),
    "Trichy":     (10.7905, 78.7047),
    "Salem":      (11.6643, 78.1460),
    "Erode":      (11.3410, 77.7172),
    "Vellore":    (12.9165, 79.1325),
    "Tirunelveli":(8.7139,  77.7567),
    "Thoothukudi":(8.7642,  78.1348),
    "Dindigul":   (10.3673, 77.9803),
}

# Real road distances (km) between TN cities for route planning
ROAD_DISTANCES = {
    ("Chennai","Vellore"):138, ("Vellore","Chennai"):138,
    ("Chennai","Trichy"):330, ("Trichy","Chennai"):330,
    ("Chennai","Madurai"):462, ("Madurai","Chennai"):462,
    ("Chennai","Coimbatore"):500, ("Coimbatore","Chennai"):500,
    ("Chennai","Salem"):340, ("Salem","Chennai"):340,
    ("Chennai","Erode"):430, ("Erode","Chennai"):430,
    ("Chennai","Dindigul"):430, ("Dindigul","Chennai"):430,
    ("Chennai","Tirunelveli"):620, ("Tirunelveli","Chennai"):620,
    ("Chennai","Thoothukudi"):640, ("Thoothukudi","Chennai"):640,
    ("Coimbatore","Salem"):155, ("Salem","Coimbatore"):155,
    ("Coimbatore","Erode"):80, ("Erode","Coimbatore"):80,
    ("Coimbatore","Madurai"):210, ("Madurai","Coimbatore"):210,
    ("Coimbatore","Tirunelveli"):310, ("Tirunelveli","Coimbatore"):310,
    ("Coimbatore","Trichy"):225, ("Trichy","Coimbatore"):225,
    ("Madurai","Trichy"):140, ("Trichy","Madurai"):140,
    ("Madurai","Tirunelveli"):160, ("Tirunelveli","Madurai"):160,
    ("Madurai","Thoothukudi"):140, ("Thoothukudi","Madurai"):140,
    ("Madurai","Dindigul"):65, ("Dindigul","Madurai"):65,
    ("Trichy","Salem"):170, ("Salem","Trichy"):170,
    ("Trichy","Dindigul"):100, ("Dindigul","Trichy"):100,
    ("Salem","Erode"):65, ("Erode","Salem"):65,
    ("Salem","Vellore"):185, ("Vellore","Salem"):185,
    ("Tirunelveli","Thoothukudi"):55, ("Thoothukudi","Tirunelveli"):55,
}

DEMAND_LEVELS = {(0.0,0.4):"Low",(0.4,0.7):"Medium",(0.7,1.01):"High"}

OPERATOR_MAP  = {"Tata Power":0,"ChargeZone":1,"Ather":2}
CHARGER_MAP   = {"Slow AC":0,"Fast DC":1,"Ultra Fast DC":2}
CONNECTOR_MAP = {"Type2":0,"CCS":1,"CHAdeMO":2}
POI_MAP       = {"Hospital":0,"Mall":1,"Office":2,"Highway":3,"Residential":4}
DAY_MAP       = {"Mon":0,"Tue":1,"Wed":2,"Thu":3,"Fri":4,"Sat":5,"Sun":6}
