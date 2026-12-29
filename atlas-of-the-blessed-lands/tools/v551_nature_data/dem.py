import rasterio,numpy as np,os
from scipy import ndimage as I
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
D=os.environ['NATURE_DATA']+'/'
def mos(x0,x1,y0,y1):
    R=[]
    for y in range(y1-1,y0-1,-1):
        r=[]
        for x in range(x0,x1):
            n=f'Copernicus_DSM_COG_30_N{y:02d}_00_E{x:03d}_00_DEM'
            with rasterio.open(f'https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif') as d: r.append(d.read(1,out_shape=(1200,1200)))
        R.append(np.hstack(r))
    return np.vstack(R)
for n,b,s,levels in [('dead',(35,36,30,33),(35.5,31.5),(-425,-420,-410,-400,-395)),('urmia',(44,47,36,39),(45.4,37.8),(1271,1274.1,1276,1277,1278))]:
    a=mos(*b); np.save(D+'dem_'+n+'.npy',a.astype('f4')); w=(111.32/1200)**2*np.cos(np.radians((b[2]+b[3])/2)); r,c=int((b[3]-s[1])*1200),int((s[0]-b[0])*1200); print(n,'surface at seed',a[r,c])
    for L in levels:
        l,_=I.label(a<=L); print('  level',L,'area km2',round((l==l[r,c]).sum()*w) if l[r,c] else None)
