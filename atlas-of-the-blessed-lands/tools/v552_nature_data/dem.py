import rasterio,numpy as np,os,sys,concurrent.futures as F
from scipy import ndimage as I
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
def t(j):
    x,y=j; n=f'Copernicus_DSM_COG_30_N{y:02d}_00_E{x:03d}_00_DEM'
    with rasterio.open(f'https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif') as d: return d.read(1,out_shape=(1200,1200))
for n,(x0,x1,y0,y1),sd,lv in [('aral',(58,62,43,47),[(58.6,45.0),(60.8,46.4)],(42,48,51,52,53,54)),('chad',(12,16,11,15),[(14.35,13.05)],(279,280,281,282,283)),('sevan',(44,46,40,41),[(45.35,40.35)],(1901,1916))]:
    J=[(x,y) for y in range(y1-1,y0-1,-1) for x in range(x0,x1)]
    with F.ThreadPoolExecutor(16) as ex: a=list(ex.map(t,J))
    w=x1-x0; a=np.vstack([np.hstack(a[i:i+w]) for i in range(0,len(a),w)]).astype('f4'); np.save(os.environ['NATURE_DATA']+f'/dem_{n}.npy',a); s=I.median_filter(a[::2,::2],5); k=(111.32/600)**2*np.cos(np.radians((y0+y1)/2))
    for x,y in sd: print(n,'at seed',s[int((y1-y)*600),int((x-x0)*600)])
    for L in lv:
        l,_=I.label(s<=L); q=np.unique([l[int((y1-y)*600),int((x-x0)*600)] for x,y in sd]); f=np.isin(l,q[q>0]); r=np.where(f); print('  ',n,L,round(f.sum()*k),'km2 edge touch',bool(f[0].any()|f[-1].any()|f[:,0].any()|f[:,-1].any()),flush=True)
