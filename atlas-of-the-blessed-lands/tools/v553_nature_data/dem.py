import numpy as np,os,io,sys,json,urllib.request as U,concurrent.futures as F
from PIL import Image
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
D=os.environ['NATURE_DATA']+'/'; C=json.load(open(sys.argv[1]+'/src/caliph.json')); V=unary_union([Polygon(p[0],p[1:]).buffer(0) for k in('shj','me9','grm','tib','sup') for p in C[k]['polys']]).buffer(.1)
z=7; n=2**z; lon=lambda x:x/n*360-180; lat=lambda y:np.degrees(np.arctan(np.sinh(np.pi*(1-2*y/n))))
x0=int((-33+180)/360*n); x1=int((183+180)/360*n)+1; f=lambda la:(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n; y0=int(f(63)); y1=int(f(-24))+1
J=[(x,y) for x in range(x0,x1) for y in range(y0,y1) if box(lon(x),lat(y+1),lon(x+1),lat(y)).intersects(V)]; print(len(J),flush=True)
def one(j):
    x,y=j
    for i in range(5):
        try: a=np.asarray(Image.open(io.BytesIO(U.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x%n}/{y}.png',timeout=40).read())).convert('RGB')).astype('f4'); return j,a[...,0]*256+a[...,1]+a[...,2]/256-32768
        except Exception as e: er=e
    return j,None
A=np.zeros(((y1-y0)*256,(x1-x0)*256),'i2'); bad=0
with F.ThreadPoolExecutor(32) as ex:
    for (x,y),a in ex.map(one,J):
        if a is None: bad+=1; continue
        A[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
np.save(D+'dem.npy',A); json.dump({'z':z,'x0':x0,'y0':y0},open(D+'dem.json','w')); print(A.shape,'bad',bad,A.min(),A.max())
