"""Reproduce the synthetic reduced rack-model forecasting experiment (not measured D2C data)."""
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import matplotlib.pyplot as plt

def main():
    out=Path(__file__).resolve().parent
    rng=np.random.default_rng(42)
    rows=[]
    dt=.125
    for run in range(300):
        P=rng.uniform(40e3,80e3)
        B=rng.uniform(38,48)
        T=rng.uniform(65,75)
        F=rng.uniform(1.65,2.5)
        h=float(rng.choice([480,650]))
        cp=2150 if h==650 else 1950
        C=.65*(810 if h==650 else 850)*cp
        X=30.
        dur=rng.uniform(.25,4)
        trace=[]
        for k in range(40):
            t=k*dt
            f=0 if t<dur else F
            trace.append([T,B,X,f,F,P,h,t])
            G=1/(.00025+1/(12*h*max(.08,f**.8)))
            q=G*(T-B)/16
            p=P*.1*(.95+.05*np.exp(.015*(T-40)))*(.8 if T>=75 else 1)
            heat=f*cp*(B-X)
            T+=dt*(p-q)/1125
            B+=dt*(16*q-heat-14.3*(B-25))/C
            X+=dt*(heat-6500*(X-25))/85000
            if T>=82: break
        for k in range(len(trace)-4):
            rows.append([run,*trace[k],trace[k+4][0]])
    a=pd.DataFrame(rows,columns=['run','T','B','X','flow','command','load','h','elapsed','target'])
    tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(a,groups=a.run))
    features=list(a.columns[1:-1])
    model=xgb.XGBRegressor(n_estimators=180,max_depth=4,learning_rate=.06,n_jobs=2,random_state=42)
    model.fit(a.iloc[tr][features],a.iloc[tr].target)
    y=a.iloc[te].target.to_numpy()
    pred=model.predict(a.iloc[te][features])
    baseline=a.iloc[te]['T'].to_numpy()
    for name,z in [('XGBoost',pred),('Persistence',baseline)]:
        print(name, 'MAE',mean_absolute_error(y,z),'RMSE',mean_squared_error(y,z)**.5,
              'R2',r2_score(y,z),'Max error',max(abs(y-z)))
    a['split']='train'
    a.loc[te,'split']='test'
    a.to_csv(out/'XGBoost_D2C_thermal_dataset.csv',index=False)
    model.save_model(out/'XGBoost_thermal_model.json')
    plt.scatter(y,pred,s=4,alpha=.35)
    plt.plot([y.min(),y.max()],[y.min(),y.max()],'k--')
    plt.xlabel('Simulated target (°C)')
    plt.ylabel('Predicted (°C)')
    plt.tight_layout()
    plt.savefig(out/'xgb_validation.png',dpi=200)

if __name__=='__main__':
    main()
