"""Train range models on ev_charging_tamilnadu_dataset.csv"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd,numpy as np,joblib
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error,r2_score

DATASET=os.path.join(os.path.dirname(__file__),"dataset","ev_data.csv")
MODEL_DIR=os.path.join(os.path.dirname(os.path.dirname(__file__)),"backend","models")
os.makedirs(MODEL_DIR,exist_ok=True)

df=pd.read_csv(DATASET)
CITIES=["Chennai","Coimbatore","Madurai","Trichy","Salem","Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"]
day_map={"Mon":0,"Tue":1,"Wed":2,"Thu":3,"Fri":4,"Sat":5,"Sun":6}
poi_map={"Hospital":0,"Mall":1,"Office":2,"Highway":3,"Residential":4}
type_map={"Slow AC":0,"Fast DC":1,"Ultra Fast DC":2}
conn_map={"Type2":0,"CCS":1,"CHAdeMO":2}
oper_map={"Tata Power":0,"ChargeZone":1,"Ather":2}

df['day_enc']     =df['day_of_week'].map(day_map).fillna(2).astype(int)
df['city_enc']    =df['city'].apply(lambda c:CITIES.index(c) if c in CITIES else 0)
df['poi_enc']     =df['nearby_poi_type'].map(poi_map).fillna(0).astype(int)
df['charger_enc'] =df['charger_type'].map(type_map).fillna(1).astype(int)
df['conn_enc']    =df['connector_type'].map(conn_map).fillna(0).astype(int)
df['oper_enc']    =df['operator'].map(oper_map).fillna(0).astype(int)
df['utilization'] =(df['occupied_ports']/df['total_ports'].clip(1)).clip(0,1)
df['est_eff']     =5.5+(150-df['charger_power_kw'])/150*4.5
df['energy_avail']=(1-df['utilization'])*df['charger_power_kw']*0.5+df['user_rating']*3
df['range_km']    =(df['energy_avail']*df['est_eff']).clip(10,650)
df['energy_per_km']=(1/df['est_eff']).round(4)

RANGE_FEATURES=['charger_power_kw','charging_time_min','avg_wait_time_min','energy_delivered_kwh',
    'total_ports','available_ports','occupied_ports','queue_length','hour','day_enc',
    'peak_hour_flag','traffic_density','temperature','rainfall','holiday_flag',
    'sentiment_score','user_rating','demand_index','city_enc','poi_enc',
    'charger_enc','conn_enc','oper_enc','overload_flag','maintenance_flag','delay_flag']

X=df[RANGE_FEATURES].fillna(df[RANGE_FEATURES].median()); y=df['range_km']
X_tr,X_te,y_tr,y_te=train_test_split(X,y,test_size=0.2,random_state=42)

print("🔵 Linear Regression...")
lr=LinearRegression(); lr.fit(X_tr,y_tr)
p=lr.predict(X_te); print(f"   MAE={mean_absolute_error(y_te,p):.2f} R²={r2_score(y_te,p):.4f}")
joblib.dump(lr,os.path.join(MODEL_DIR,"linear_model.pkl")); print("   ✅ linear_model.pkl")

print("🟣 Gradient Boosting...")
gbr=GradientBoostingRegressor(n_estimators=300,max_depth=6,learning_rate=0.08,subsample=0.85,min_samples_leaf=5,random_state=42)
gbr.fit(X_tr,y_tr); p=gbr.predict(X_te); print(f"   MAE={mean_absolute_error(y_te,p):.2f} R²={r2_score(y_te,p):.4f}")
joblib.dump(gbr,os.path.join(MODEL_DIR,"xgboost_model.pkl")); print("   ✅ xgboost_model.pkl")

lr_e=LinearRegression(); lr_e.fit(X_tr,df.loc[X_tr.index,'energy_per_km'])
joblib.dump(lr_e,os.path.join(MODEL_DIR,"energy_lr_model.pkl"))
joblib.dump(RANGE_FEATURES,os.path.join(MODEL_DIR,"range_feature_names.pkl"))
joblib.dump({'day':day_map,'poi':poi_map,'type':type_map,'conn':conn_map,'oper':oper_map,'city':CITIES},os.path.join(MODEL_DIR,"encoders.pkl"))
print("🎉 Done")
