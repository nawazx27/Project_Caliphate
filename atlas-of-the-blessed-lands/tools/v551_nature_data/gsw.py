import rasterio,numpy as np,os,concurrent.futures as F
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
D=os.environ['NATURE_DATA']+'/'
J={'marsh':(45.6,30.05,48.4,32.4),'urmia':(44.9,36.9,46.2,38.4),'hamun':(60.7,30.1,62.0,31.7),'fars':(52.2,29.0,54.6,30.0),'gavkhuni':(52.5,32.0,53.2,32.5),'tuz':(32.8,38.2,34.3,39.3),'burdur':(29.4,37.3,30.0,38.3),'burdur2':(30.0,37.3,30.6,38.3),'aksehir':(31.0,37.3,32.3,38.9),'marmara':(27.8,38.5,28.2,38.75),'sultan':(35.0,38.1,35.6,38.5)}
def one(k):
    x0,y0,x1,y1=J[k]; X=int(x0//10*10); Y=int(-(-y1//10)*10)
    with rasterio.open(f'https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{X}E_{Y}Nv1_4_2021.tif') as d:
        a=d.read(1,window=from_bounds(x0,y0,x1,y1,d.transform).round_offsets().round_lengths(),boundless=True,fill_value=0)
    np.save(D+'gsw_'+k+'.npy',a); m=(a>0)&(a<=100); w=np.cos(np.radians((y0+y1)/2))*(111.32/4000)**2
    return k,a.shape,'ever water km2',round(m.sum()*w),'>=25% of the time',round(((a>=25)&(a<=100)).sum()*w)
with F.ThreadPoolExecutor(5) as ex:
    for r in ex.map(one,J): print(*r)
