import os,urllib.request as U,numpy as np,concurrent.futures as F,numcodecs
B='https://storage.googleapis.com/weatherbench2/datasets/era5-hourly-climatology/1990-2019_6h_1440x721.zarr/'; D=os.environ['NATURE_DATA']+'/'
def g(u):
    for i in range(5):
        try: return U.urlopen(u,timeout=60).read()
        except Exception as e: er=e
    raise er
bl=numcodecs.Blosc(); lat=np.frombuffer(bl.decode(g(B+'latitude/0')),'<f4'); lon=np.frombuffer(bl.decode(g(B+'longitude/0')),'<f4')
yi=np.where((lat>=-25)&(lat<=64))[0]; lw=np.where(lon>=184,lon-360,lon); xi=np.where((lw>=-34)&(lw<=184))[0]; xi=xi[np.argsort(lw[xi])]
def one(v,h,d):
    a=np.frombuffer(bl.decode(g(B+f'{v}/{h}.{d}.0.0')),'<f4').reshape(3,3,721,1440)[:(3 if h==0 else 1),:, yi[0]:yi[-1]+1, :][...,xi]
    return h,d,a.sum(0)
ds=list(range(0,122,2)); P=0; M=np.zeros((36,len(yi),len(xi)),'f4')
with F.ThreadPoolExecutor(12) as ex:
    for h,d,a in ex.map(lambda j:one('total_precipitation_6hr',*j),[(h,d) for h in(0,1) for d in ds]): P=P+a.mean(0)
    dt=[int(round(i*365/36/3)) for i in range(36)]   # 36 times through the year, every 10 days
    for h,i,a in ex.map(lambda j:(lambda r:(j[0],j[2],r[2]))(one('2m_temperature',j[0],j[1])),[(h,d,i) for h in(0,1) for i,d in enumerate(dt)]): M[i]+=a.mean(0)
P=P/len(ds)*365.25*1000; M=M/4-273.15
z=None
try: z=np.frombuffer(bl.decode(g(B.replace('era5-hourly-climatology/1990-2019_6h_1440x721','era5/1959-2023_01_10-full_37-1h-0p25deg-chunk-1')+'geopotential_at_surface/0.0')),'<f4')
except Exception as e: print('geopotential',e)
np.savez(D+'clim.npz',P=P,M=M,lat=lat[yi],lon=lw[xi],**({} if z is None else {'Z':z})); print(P.shape,M.shape,None if z is None else z.shape)
