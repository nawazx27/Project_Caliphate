import rasterio,numpy as np,os,concurrent.futures as F
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
D=os.environ['NATURE_DATA']+'/'
J={'marsh':(45.6,30.05,49.2,32.4)}
def one(k):
    x0,y0,x1,y1=J[k]; X=int(x0//10*10); Y=int(-(-y1//10)*10)
    with rasterio.open(f'https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{X}E_{Y}Nv1_4_2021.tif') as d:
        a=d.read(1,window=from_bounds(x0,y0,x1,y1,d.transform).round_offsets().round_lengths(),boundless=True,fill_value=0)
    np.save(D+'gsw_'+k+'.npy',a); m=(a>0)&(a<=100); w=np.cos(np.radians((y0+y1)/2))*(111.32/4000)**2
    return k,a.shape,'ever water km2',round(m.sum()*w),'>=25% of the time',round(((a>=25)&(a<=100)).sum()*w)
with F.ThreadPoolExecutor(5) as ex:
    for r in ex.map(one,J): print(*r)
