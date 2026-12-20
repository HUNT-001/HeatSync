"""ThermoReserve standby-boiler simulation (synthetic demand, minute steps).

Compares standby policies for a 5 t/h plant with a steam store, at a 5% steam-shortfall
risk when the duty boiler trips. Writes results/standby_results.csv (about 700 rows)
and prints the comparison. Takes a few minutes on two CPU cores; seeds are fixed.
Run from the repo root:  python model/standby_sim.py
"""
import os
os.makedirs("results", exist_ok=True)

import numpy as np, pandas as pd, time
# PASS MARKS fixed before running, at P(steam shortfall | duty trip) <= 5%:
#  G1: advisor uses >=30% less standby fuel than always-hot
#  G2: advisor uses >=10% less standby fuel than the best simpler rule
CAP=5.0; RATED_KW=3900.; DAYS=56; N=DAYS*1440; H=70   # 5 t/h boilers; synthetic demand
def demand(seed,days):
    r=np.random.default_rng(seed); n=days*1440+H+5; t=np.arange(n); h=(t/60)%24; dow=(t//1440)%7
    base=np.interp(h,[0,5,7,10,13,14,17,21,23,24],[1.6,1.6,3.0,3.5,2.9,3.4,3.4,2.6,1.9,1.6])
    base=np.where(dow==6,base*0.45,base)
    e=r.normal(size=n); a=np.zeros(n); ph=np.exp(-1/45); s=.35*np.sqrt(1-ph*ph)
    for i in range(1,n): a[i]=ph*a[i-1]+s*e[i]
    d=base+a*base/3
    p=(base/3)*(10/1440)                           # ~10 batch pulses/day
    for i in np.flatnonzero(r.random(n)<p): d[i:i+r.integers(10,30)]+=r.uniform(.5,1.6)
    return np.clip(d,.3,6.5)
def ema(d,k=10):
    o=np.empty_like(d); o[0]=d[0]; b=1/k
    for i in range(1,len(d)): o[i]=o[i-1]+b*(d[i]-o[i-1])
    return o
def feats(d):
    m=ema(d); n=len(d); hr=((np.arange(n)//60)%24); sun=((np.arange(n)//1440)%7==6)
    return m,hr//2+12*sun,np.digitize(m,[1.2,2,2.6,3.2,3.8])
QS=[.5,.8,.9,.95,.99]; t0=time.time()
def table(seeds,days=112):
    acc=[]
    for s in seeds:
        d=demand(s,days); m,a,b=feats(d); c=np.r_[0,np.cumsum(d)]/60*1000; i=np.arange(0,days*1440,3)
        acc.append((a[i],b[i],m[i],c,i))
    return acc
tr=table(range(100,106)); ca=table(range(200,204))
Q=np.zeros((len(QS),H+1,24,6))
A,B,M=[np.concatenate([x[k] for x in tr]) for k in range(3)]
Ac,Bc,Mc=[np.concatenate([x[k] for x in ca]) for k in range(3)]
grp=A*6+B; order=np.argsort(grp); cuts=np.searchsorted(grp[order],np.arange(145))
for r in range(1,H+1):
    res=np.concatenate([(x[3][x[4]+r]-x[3][x[4]]) for x in tr])-M*r/60*1000
    rc=np.concatenate([(x[3][x[4]+r]-x[3][x[4]]) for x in ca])-Mc*r/60*1000
    gl=np.quantile(res,QS); rs=res[order]
    for k in range(144):
        z=rs[cuts[k]:cuts[k+1]]
        Q[:,r,k//6,k%6]=np.quantile(z,QS) if len(z)>150 else gl
    for j,q in enumerate(QS): Q[j,r]+=np.quantile(rc-Q[j,r,Ac,Bc],q)   # split-conformal shift
print("forecaster s",time.time()-t0)
SE=8; D=np.stack([demand(s,DAYS) for s in range(SE)],1); F=[feats(D[:,s]) for s in range(SE)]
Mt,At,Bt=[np.stack([f[k] for f in F],1) for k in range(3)]
C=np.vstack([np.zeros(SE),np.cumsum(D,0)])/60*1000
for j,q in enumerate(QS):
    i=np.arange(0,N,7); print("coverage",q,[round(float(np.mean((C[i+r]-C[i])<=Mt[i]*r/60*1000+Q[j,r,At[i],Bt[i]])),3) for r in (5,20,60)])
print("demand mean/p95/max",D.mean(),np.quantile(D,.95),D.max(),"share>5",(D>5).mean())
TYPES={"once-through":(5,1,100.),"fire-tube 30 min":(30,3,1000.),"fire-tube 60 min":(60,5,1750.)} # cold start, hot-to-load min, stored heat kWh
NAMES=["always hot","always cold","demand threshold","fixed warm setpoint","simple store rule","advisor"]
POL=[("always hot",0),("always cold",0)]+[("demand threshold",x) for x in(1.,1.8,2.5,3.2,4.)]+[("fixed warm setpoint",x) for x in(.3,.5,.6,.7,.8,.9,.95)]+[("simple store rule",x) for x in(.8,1.,1.1,1.2,1.35,1.5,1.8)]+[("advisor",j) for j in range(len(QS))]
def run(loss=.025,stores=(300,900,1800),types=TYPES):
    cfg=[(ty,st,p,x) for ty in types for st in stores for p,x in POL]; K=len(cfg)
    Tc,Th,E=[np.array([types[c[0]][i] for c in cfg],float)[:,None] for i in range(3)]
    cap=np.array([c[1] for c in cfg],float)[:,None]
    pi=np.array([NAMES.index(c[2]) for c in cfg]); x=np.array([c[3] for c in cfg],float)[:,None]
    ix=[np.flatnonzero(pi==k) for k in range(6)]; qj=x[ix[5]].astype(int)
    L=loss*RATED_KW; S=np.repeat(cap,SE,1); w=np.ones((K,SE)); w[ix[1]]=0; y=np.repeat(D[0][None],K,0).copy(); on=np.zeros((K,SE),bool)
    fuel,unm,sf,kg,wm=[np.zeros((K,SE)) for _ in range(5)]; col=np.arange(SE); heat=np.zeros((K,SE),bool)
    for t in range(N):
        d=D[t]; tg=np.clip(Mt[t]+1.2*(cap-S)/cap,.8,CAP); y+=np.clip(tg-y,-.05,.05)
        on=(on&(S<.9*cap))|(S<.3*cap)
        rem=(1-w)*Tc+Th; ready=w>=.999
        S=S+(y-d+np.where(on&ready,CAP,0))*1000/60; unm+=np.maximum(-S,0); S=np.clip(S,0,cap)
        r=np.ceil(rem-1e-9).astype(int); sh=C[t+r,col]-C[t]-S; sf+=sh>8; kg+=np.maximum(sh,0)   # if the duty boiler trips this minute
        heat[ix[0]]=True; heat[ix[1]]=False; heat[ix[2]]=Mt[t]>x[ix[2]]; heat[ix[3]]=w[ix[3]]<x[ix[3]]
        k=ix[4]; heat[k]=Mt[t]*rem[k]/60*1000*x[k]>S[k]
        k=ix[5]; rk=r[k]; heat[k]=Mt[t]*rk/60*1000+Q[qj,rk,At[t],Bt[t]]>S[k]
        los=L*w/60; q=np.where(heat|on,np.minimum(E/Tc+los,(1-w)*E+los),0)
        fuel+=np.where(on&ready,0,q); w=np.clip(w+(q-los)/E,0,1); wm+=w
    o=pd.DataFrame(cfg,columns=["backup","store_kg","policy","setting"])
    o["fuel_kWh_day"]=fuel.mean(1)/.85/DAYS; o["fuel_sd"]=fuel.std(1,ddof=1)/.85/DAYS; o["p_short_trip"]=sf.mean(1)/N; o["p_sd"]=sf.std(1,ddof=1)/N
    o["kg_short_trip"]=kg.mean(1)/N; o["mean_temp"]=wm.mean(1)/N; o["unmet_normal_kg_day"]=unm.mean(1)/DAYS; o["loss"]=loss
    return o
res=run(); print("total s",time.time()-t0)
res.to_csv("results/standby_results.csv",index=False)
print(res.drop(columns=["loss"]).round(3).to_string())


# ---- summary at 5% shortfall risk ----

def at5(g,p0=.05):
    g=g.sort_values("p_short_trip"); p=np.log(g.p_short_trip.clip(1e-5)); f=g.fuel_kWh_day.values
    if g.p_short_trip.min()>p0: return np.nan,np.nan
    if g.p_short_trip.max()<=p0: i=g.fuel_kWh_day.idxmin(); return g.fuel_kWh_day.min(),g.setting[i]
    return np.interp(np.log(p0),p,f),np.interp(np.log(p0),p,g.setting)
def summ(res):
    out=[]
    for (b,s),g in res.groupby(["backup","store_kg"],sort=False):
        hot=g[g.policy=="always hot"].iloc[0]; cold=g[g.policy=="always cold"].iloc[0]; d=dict(backup=b,store=s,hot=hot.fuel_kWh_day,cold_p=cold.p_short_trip,cold_fuel=cold.fuel_kWh_day)
        for p in NAMES[2:]: d[p],d[p+" set"]=at5(g[g.policy==p])
        simp=np.nanmin([d[p] for p in NAMES[2:5]]+([cold.fuel_kWh_day] if cold.p_short_trip<=.05 else []))
        d["G1 vs hot %"]=100*(1-d["advisor"]/hot.fuel_kWh_day); d["G2 vs best simple %"]=100*(1-d["advisor"]/simp); d["simple_vs_hot %"]=100*(1-simp/hot.fuel_kWh_day); out.append(d)
    return pd.DataFrame(out)
pd.set_option("display.width",250); s=summ(res); print(s.round(3).T.to_string())
allr=[res]
for l in (.01,.04):
    z=run(loss=l); allr.append(z); q=summ(z); print("loss",l); print(q[["backup","store","hot","advisor","G1 vs hot %","G2 vs best simple %"]].round(2).to_string())
pd.concat(allr).to_csv("results/standby_results.csv",index=False)
for b in (50,80): print("vessel m3 for 900/1800 kg at",b,900/b,1800/b)

