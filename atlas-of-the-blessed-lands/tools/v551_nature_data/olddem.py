import rasterio,numpy as np,os
from scipy import ndimage as I
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
D=os.environ['NATURE_DATA']+'/'
for n,(x,y),b,lv in [('hula',(35.61,33.08),(35,33),(62,64,66,68,70)),('amik',(36.33,36.35),(36,36),(79,80,81,82,83,84)),('karla',(22.83,39.49),(22,39),(42,44,46,48,50)),('copais',(23.0,38.45),(22,38),(92,94,95,96,97))]:
    u=f'Copernicus_DSM_COG_30_N{b[1]:02d}_00_E{b[0]:03d}_00_DEM'
    with rasterio.open(f'https://copernicus-dem-90m.s3.amazonaws.com/{u}/{u}.tif') as d: a=d.read(1,out_shape=(1200,1200))
    if n=='hula': 
        pass
    np.save(D+f'dem_{n}.npy',a); r,c=int((b[1]+1-y)*1200),int((x-b[0])*1200); w=(111.32/1200)**2*np.cos(np.radians(y)); s=I.median_filter(a,5); print(n,'floor',round(float(s[r-12:r+12,c-12:c+12].min()),1),end=' ')
    for L in lv:
        l,_=I.label(s<=L); z=l[r-12:r+12,c-12:c+12]; z=z[z>0]; print(L,round((l==np.bincount(z).argmax()).sum()*w) if z.size else None,end=' | ')
    print()
