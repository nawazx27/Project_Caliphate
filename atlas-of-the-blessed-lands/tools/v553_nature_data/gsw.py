import rasterio,numpy as np,os,json,math,sys,concurrent.futures as F
from rasterio.windows import from_bounds
from shapely.geometry import shape,Polygon
from shapely.strtree import STRtree
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1'); R=sys.argv[1]; D=os.environ['NATURE_DATA']
M=np.load(D+'/mask.npy',mmap_mode='r'); W=json.load(open(R+'/src/water.json')); L=[Polygon(p[0]).buffer(0) for l in W['lakes'] for p in l['polys']]+[Polygon(p[0]).buffer(0) for p in W['seasonal']]; T=STRtree(L); J=[]
for f in json.load(open(R+'/lakes.geojson'))['features']:
    g=shape(f['geometry']).buffer(0); a=g.representative_point(); km=g.area*111.32**2*math.cos(math.radians(a.y))
    if km<40 or not(-33<a.x<183 and -24<a.y<63) or not M[int((63-a.y)*100),int((a.x+33)*100)]: continue
    if sum(L[i].intersection(g).area for i in T.query(g))/g.area<.35: J.append((round(km),f['properties'].get('name'),round(a.x,3),round(a.y,3),[round(v,3) for v in g.bounds]))
def one(j):
    km,n,x,y,b=j; b=[b[0]-.05,b[1]-.05,b[2]+.05,b[3]+.05]; tx=math.floor(x/10)*10; ty=math.floor(y/10)*10+10
    u=f"https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{abs(tx)}{'E' if tx>=0 else 'W'}_{abs(ty)}{'N' if ty>=0 else 'S'}v1_4_2021.tif"
    b=[max(b[0],tx),max(b[1],ty-10),min(b[2],tx+10),min(b[3],ty)]
    with rasterio.open(u) as d: a=d.read(1,window=from_bounds(*b,d.transform))
    k=(.111320*.25)**2*math.cos(math.radians(y)); v=[round(float(((a>=t)&(a<=100)).sum())*k) for t in (10,50,75)]; return j,b,a,v
print(len(J),flush=True); out=[]
with F.ThreadPoolExecutor(8) as ex:
    for j,b,a,v in ex.map(one,J): out.append((j,b)); np.save(f'{D}/miss_{len(out)-1}.npy',a); print(len(out)-1,j[:4],'water at least 10, 50, 75% of the time, km2:',v,flush=True)
json.dump(out,open(D+'/miss.json','w'))
