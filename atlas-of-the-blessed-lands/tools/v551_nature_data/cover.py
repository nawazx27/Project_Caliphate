import rasterio,numpy as np,os,concurrent.futures as F
from rasterio.enums import Resampling
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
X0,X1,Y0,Y1=15,66,-6,45; N=600; G=np.zeros(((Y1-Y0)//3*N,(X1-X0)//3*N),'u1'); miss=[]
def one(j):
    x,y=j; n=('N%02d'%y if y>=0 else 'S%02d'%-y)+'E%03d'%x
    try:
        with rasterio.open(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{n}_Map.tif') as d: return j,d.read(1,out_shape=(N,N),resampling=Resampling.nearest)
    except Exception as e: return j,('404' if '404' in str(e) else str(e)[:80])
with F.ThreadPoolExecutor(16) as ex:
    for (x,y),a in ex.map(one,[(x,y) for x in range(X0,X1,3) for y in range(Y0,Y1,3)]):
        if isinstance(a,str): miss.append((x,y,a)); continue
        r=(Y1-3-y)//3*N; c=(x-X0)//3*N; G[r:r+N,c:c+N]=a
np.save(os.environ['NATURE_DATA']+'/cover.npy',G); print(G.shape,np.unique(G,return_counts=True)); print([m for m in miss if m[2]!='404'],[(m[0],m[1]) for m in miss])
