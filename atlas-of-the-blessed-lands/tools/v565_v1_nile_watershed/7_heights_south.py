import rasterio,numpy as np,os,concurrent.futures as F
from rasterio.enums import Resampling
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
X0,X1,Y0,Y1,N=29,40,-9,-1,600; A=np.full(((Y1-Y0)*N,(X1-X0)*N),np.nan,'f4'); miss=[]
def one(j):
    x,y=j; n=f"Copernicus_DSM_COG_30_{'N%02d'%y if y>=0 else 'S%02d'%-y}_00_E{x:03d}_00_DEM"
    for i in range(3):
        try:
            with rasterio.open(f'https://copernicus-dem-90m.s3.eu-central-1.amazonaws.com/{n}/{n}.tif') as d: return j,d.read(1).reshape(N,2,N,2).mean((1,3))
        except Exception as e: er=str(e)[:80]
    return j,er
with F.ThreadPoolExecutor(24) as ex:
    for (x,y),a in ex.map(one,[(x,y) for x in range(X0,X1) for y in range(Y0,Y1)]):
        if isinstance(a,str): miss.append((x,y,a)); continue
        A[(Y1-1-y)*N:(Y1-y)*N,(x-X0)*N:(x-X0+1)*N]=a
np.save('dem2.npy',A); print(A.shape,np.nanmin(A),np.nanmax(A),'missing',miss)
