"""Version 564: fetch only the land-cover and height tiles of V1's new land that the nature data did not hold yet"""
import rasterio,numpy as np,os,io,json,sys,urllib.request as U,concurrent.futures as F
from rasterio.enums import Resampling
from PIL import Image
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
D=os.environ['NATURE_DATA']+'/'; C=json.load(open(sys.argv[1]+'/src/caliph.json')); V=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in C['shj']['polys']]); N=300
G=np.load(D+'cover.npy'); T=[(x,y) for x in range(15,45,3) for y in range(-12,15,3) if box(x,y,x+3,y+3).intersects(V) and not G[(60-y)//3*N:(60-y)//3*N+N,(x+33)//3*N:(x+33)//3*N+N].any()]; print('cover tiles',T)
def one(j):
    x,y=j; n=('N%02d'%y if y>=0 else 'S%02d'%-y)+'E%03d'%x
    try:
        with rasterio.open(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{n}_Map.tif') as d: return j,d.read(1,out_shape=(N,N),resampling=Resampling.nearest)
    except Exception as e: return j,str(e)[:90]
with F.ThreadPoolExecutor(16) as ex:
    for (x,y),a in ex.map(one,T):
        if isinstance(a,str): print('missing',x,y,a); continue
        r=(60-y)//3*N; c=(x+33)//3*N; G[r:r+N,c:c+N]=a
np.save(D+'cover.npy',G)
A=np.load(D+'dem.npy'); dj=json.load(open(D+'dem.json')); n=2**dj['z']; W=V.buffer(.1); lon=lambda x:x/n*360-180; lat=lambda y:float(np.degrees(np.arctan(np.sinh(np.pi*(1-2*y/n)))))
J=[(x,y) for x in range(69,81) for y in range(58,69) if box(lon(x),lat(y+1),lon(x+1),lat(y)).intersects(W) and not A[(y-dj['y0'])*256:(y-dj['y0']+1)*256,(x-dj['x0'])*256:(x-dj['x0']+1)*256].any()]; print('height tiles',J)
def two(j):
    for i in range(5):
        try: a=np.asarray(Image.open(io.BytesIO(U.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{dj["z"]}/{j[0]}/{j[1]}.png',timeout=40).read())).convert('RGB')).astype('f4'); return j,a[...,0]*256+a[...,1]+a[...,2]/256-32768
        except Exception as e: er=e
    raise er
with F.ThreadPoolExecutor(8) as ex:
    for (x,y),a in ex.map(two,J): A[(y-dj['y0'])*256:(y-dj['y0']+1)*256,(x-dj['x0'])*256:(x-dj['x0']+1)*256]=a
np.save(D+'dem.npy',A)
m=np.load(D+'mask.npy',mmap_mode='r'); print('cells of V1 without cover',(((m[4500:7400,5000:7900]&1)>0)&(G[4500:7400,5000:7900]==0)).sum())
