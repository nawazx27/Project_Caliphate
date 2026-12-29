import os,json,urllib.request as U,numpy as np,sys,concurrent.futures as F
import numcodecs
B='https://storage.googleapis.com/weatherbench2/datasets/era5-hourly-climatology/1990-2019_6h_1440x721.zarr/'
D=os.environ['NATURE_DATA']+'/'
def g(u):
    for i in range(5):
        try: return U.urlopen(u,timeout=60).read()
        except Exception as e: er=e
    raise er
bl=numcodecs.Blosc()
lat=np.frombuffer(bl.decode(g(B+'latitude/0')),'<f4'); lon=np.frombuffer(bl.decode(g(B+'longitude/0')),'<f4')
yi=np.where((lat>=-16)&(lat<=58))[0]; lw=np.where(lon>180,lon-360,lon); xi=np.where((lw>=-34)&(lw<=91))[0]; xi=xi[np.argsort(lw[xi])]; lon=lw
def one(v,h,d):
    a=np.frombuffer(bl.decode(g(B+f'{v}/{h}.{d}.0.0')),'<f4').reshape(3,3,721,1440)[:(3 if h==0 else 1),:, yi[0]:yi[-1]+1, :][...,xi]
    return h,a.sum(0).mean(0)
ds=list(range(0,122,2)); P=0; T=0
with F.ThreadPoolExecutor(10) as ex:
    for h,a in ex.map(lambda j:one('total_precipitation_6hr',*j),[(h,d) for h in(0,1) for d in ds]): P=P+a
    dt=list(range(2,122,10))
    for h,a in ex.map(lambda j:one('2m_temperature',*j),[(h,d) for h in(0,1) for d in dt]): T=T+a
P=P/len(ds)*365.25*1000; T=T/len(dt)/4-273.15
np.savez(D+'clim.npz',P=P,T=T,lat=lat[yi],lon=lon[xi])
f=lambda x,y:(round(float(P[np.abs(lat[yi]-y).argmin(),np.abs(lon[xi]-x).argmin()])),round(float(T[np.abs(lat[yi]-y).argmin(),np.abs(lon[xi]-x).argmin()]),1))
for n,x,y in [('Cairo',31.2,30.05),('Riyadh',46.7,24.7),('Jerusalem',35.2,31.8),('Amman',35.9,31.95),('Baghdad',44.4,33.3),('Tehran',51.4,35.7),('Rasht',49.6,37.3),('Athens',23.7,38),('Ankara',32.85,39.9),('Khartoum',32.5,15.6),('Juba',31.6,4.85),('Addis',38.75,9),('Mogadishu',45.3,2.05),('Sanaa',44.2,15.35),('Skopje',21.4,42)]: print(n,f(x,y))
