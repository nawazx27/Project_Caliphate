import rasterio,numpy as np,os,concurrent.futures as F
from scipy import ndimage as I
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
def t(j):
    x,y=j; n=f'Copernicus_DSM_COG_30_N{y:02d}_00_E{x:03d}_00_DEM'
    with rasterio.open(f'https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif') as d: return d.read(1,out_shape=(1200,1200))
for n,(x0,x1,y0,y1),sd in [('lop',(88,93,39,42),(90.6,40.2)),('manas',(84,87,45,47),(86.0,45.85)),('ebinur',(81,84,44,46),(82.95,44.9)),('fucino',(13,14,41,43),(13.55,41.99)),('gaxun',(100,102,42,43),(100.65,42.42))]:
    J=[(x,y) for y in range(y1-1,y0-1,-1) for x in range(x0,x1)]
    with F.ThreadPoolExecutor(16) as ex: a=list(ex.map(t,J))
    w=x1-x0; a=np.vstack([np.hstack(a[i:i+w]) for i in range(0,len(a),w)]).astype('f4'); np.save(os.environ['NATURE_DATA']+f'/dem_{n}.npy',a); q=I.median_filter(a[::2,::2],5); k=(111.32/600)**2*np.cos(np.radians((y0+y1)/2)); r,c=int((y1-sd[1])*600),int((sd[0]-x0)*600); z0=float(q[r-15:r+15,c-15:c+15].min()); print(n,'low point',z0,'image',q.shape,end=': ')
    for L in [z0+v for v in (.5,1,2,3,4,5,6,8,10,12,15,18,22)]:
        l,_=I.label(q<=L); u=np.unique(l[r-15:r+15,c-15:c+15]); f=np.isin(l,u[u>0]); print(f'{L:.0f}m {f.sum()*k:.0f}',end=('* ' if f[0].any()|f[-1].any()|f[:,0].any()|f[:,-1].any() else ', '))
    print(flush=True)
