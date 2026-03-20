"""Train demand model on ev_charging_tamilnadu_dataset.csv"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd,numpy as np,joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error,r2_score

DATASET=os.path.join(os.path.dirname(__file__),"dataset","ev_data.csv")
MODEL_DIR=os.path.join(os.path.dirname(os.path.dirname(__file__)),"backend","models")
CITIES=["Chennai","Coimbatore","Madurai","Trichy","Salem","Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"]
day_map={"Mon":0,"Tue":1,"Wed":2,"Thu":3,"Fri":4,"Sat":5,"Sun":6}
poi_map={"Hospital":0,"Mall":1,"Office":2,"Highway":3,"Residential":4}

df=pd.read_csv(DATASET)
df['day_enc']=df['day_of_week'].map(day_map).fillna(2).astype(int)
df['city_enc']=df['city'].apply(lambda c:CITIES.index(c) if c in CITIES else 0)
df['poi_enc']=df['nearby_poi_type'].map(poi_map).fillna(0).astype(int)

DEMAND_FEATURES=['hour','day_enc','peak_hour_flag','traffic_density','demand_index',
                 'queue_length','overload_flag','holiday_flag','city_enc','poi_enc','temperature','rainfall']
X=df[DEMAND_FEATURES].fillna(df[DEMAND_FEATURES].median()); y=df['demand_index']
X_tr,X_te,y_tr,y_te=train_test_split(X,y,test_size=0.2,random_state=42)

print("🟢 Demand model...")
dm=GradientBoostingRegressor(n_estimators=200,max_depth=5,learning_rate=0.1,subsample=0.8,random_state=42)
dm.fit(X_tr,y_tr); p=dm.predict(X_te); print(f"   MAE={mean_absolute_error(y_te,p):.4f} R²={r2_score(y_te,p):.4f}")
joblib.dump(dm,os.path.join(MODEL_DIR,"demand_model.pkl"))
joblib.dump(DEMAND_FEATURES,os.path.join(MODEL_DIR,"demand_feature_names.pkl"))
print("   ✅ demand_model.pkl")
