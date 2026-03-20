"""One-shot setup for ev_charging_tamilnadu_dataset.csv. Run: python setup.py"""
import subprocess,sys,os,shutil

ROOT=os.path.dirname(os.path.abspath(__file__))
def run(cmd):
    print(f"\n▶ {cmd}")
    r=subprocess.run(cmd,shell=True)
    if r.returncode!=0: print(f"  ❌ Failed"); sys.exit(r.returncode)

print("="*60); print("  EV Charge IQ — Tamil Nadu Setup"); print("="*60)
run(f"{sys.executable} -m pip install -r requirements.txt --quiet")
print("  ✅ Dependencies installed")

dataset=os.path.join(ROOT,"ml","dataset","ev_data.csv")
if not os.path.exists(dataset):
    for name in ["ev_charging_tamilnadu_dataset.csv","ev_charging_reviews_dataset.csv","ev_charging_dataset_with_reviews.csv"]:
        cand=os.path.join(ROOT,name)
        if os.path.exists(cand): shutil.copy(cand,dataset); print(f"  ✅ Dataset: {name}"); break
    else:
        print("  ❌ Place ev_charging_tamilnadu_dataset.csv in project root"); sys.exit(1)
else: print("  ✅ Dataset found")

run(f"{sys.executable} ml/train_range_model.py")
run(f"{sys.executable} ml/train_demand_model.py")

print("\n▶ Generating data files...")
import pandas as pd,numpy as np,json
os.makedirs(os.path.join(ROOT,"data"),exist_ok=True)
df=pd.read_csv(dataset)
TN={
    'Chennai':(13.0827,80.2707),'Coimbatore':(11.0168,76.9558),'Madurai':(9.9252,78.1198),
    'Trichy':(10.7905,78.7047),'Salem':(11.6643,78.1460),'Erode':(11.3410,77.7172),
    'Vellore':(12.9165,79.1325),'Tirunelveli':(8.7139,77.7567),'Thoothukudi':(8.7642,78.1348),'Dindigul':(10.3673,77.9803),
}
SPREAD={'Chennai':0.18,'Coimbatore':0.12,'Madurai':0.10,'Trichy':0.09,'Salem':0.08,'Erode':0.07,'Vellore':0.08,'Tirunelveli':0.07,'Thoothukudi':0.07,'Dindigul':0.06}
st=df.groupby(['station_name','city']).agg(
    operator=('operator','first'),district=('district','first'),charger_type=('charger_type','first'),
    connector_type=('connector_type','first'),avg_charger_power=('charger_power_kw','mean'),
    total_ports=('total_ports','first'),avg_available=('available_ports','mean'),avg_occupied=('occupied_ports','mean'),
    avg_wait_time=('avg_wait_time_min','mean'),avg_rating=('user_rating','mean'),avg_demand_index=('demand_index','mean'),
    avg_sentiment=('sentiment_score','mean'),overload_rate=('overload_flag','mean'),
    delay_rate=('delay_flag','mean'),nearby_poi=('nearby_poi_type','first'),total_sessions=('station_name','count'),
).reset_index()
np.random.seed(42)
lats,lons=[],[]
for _,row in st.iterrows():
    clat,clon=TN.get(row['city'],(10.5,78.0)); sp=SPREAD.get(row['city'],0.08)
    lats.append(round(clat+np.random.uniform(-sp,sp),5)); lons.append(round(clon+np.random.uniform(-sp,sp),5))
st['latitude']=lats; st['longitude']=lons
st['station_id']=range(len(st))
st['available_slots']=st['avg_available'].round(0).astype(int)
st['utilization_rate']=(st['avg_occupied']/st['total_ports'].clip(1)).clip(0,1).round(3)
st.round(3).to_csv(os.path.join(ROOT,"data","stations.csv"),index=False)
print(f"  ✅ {len(st)} stations saved")

df.groupby(['city','hour']).agg(avg_traffic=('traffic_density','mean'),peak_flag=('peak_hour_flag','mean')).reset_index().to_csv(os.path.join(ROOT,"data","traffic_data.csv"),index=False)
df.groupby('city').agg(avg_temp=('temperature','mean'),avg_rainfall=('rainfall','mean')).reset_index().round(2).to_csv(os.path.join(ROOT,"data","weather_data.csv"),index=False)
with open(os.path.join(ROOT,"data","feedback.json"),"w") as f: json.dump([],f)
print("  ✅ data/ files generated")
print("\n"+"="*60); print("  ✅ Setup complete!"); print("  ▶  python backend\\app.py"); print("  ▶  open frontend\\index.html"); print("="*60)
