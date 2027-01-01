"""OSM coastline land pieces (Overture base/land, class land, release 2026-12-16.0) in boxes of 10 x 10 degrees touching the outlines -> raw/x_y.parquet"""
import sys,json,os,time,pyarrow.fs as pfs,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.parquet as pq,shapely,concurrent.futures as F
from shapely.geometry import Polygon,box
fs=pfs.S3FileSystem(anonymous=True,region='us-west-2'); f_=lambda n:pc.field(('bbox',n)); t=time.time()
C=json.load(open('/home/user/Project_Caliphate/atlas-of-the-blessed-lands/src/caliph.json')); print(C.keys())
G=shapely.union_all([shapely.make_valid(Polygon(p[0])).simplify(.02).buffer(.15) for k in('shj','me9','grm','tib','sup') for p in C[k]['polys']]); shapely.prepare(G); open('union.wkb','wb').write(shapely.to_wkb(G)); print(G.bounds,round(time.time()-t),flush=True)
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=land',filesystem=fs,format='parquet'); os.makedirs('raw',exist_ok=True)
J=[(x,y) for x in range(-40,190,10) for y in range(-30,70,10) if G.intersects(box(x,y,x+10,y+10)) and not os.path.exists(f'raw/{x}_{y}.parquet')]; print(len(J),'boxes',flush=True)
def one(j):
    x,y=j; X=x-360 if x>=180 else x
    q=d.to_table(filter=(f_('xmin')<X+10)&(f_('xmin')>=X)&(f_('ymin')<y+10)&(f_('ymin')>=y)&(pc.field('class')=='land')&(pc.field('subtype')=='land'),columns=['id','geometry','bbox']); pq.write_table(q,f'raw/{x}_{y}.tmp'); os.rename(f'raw/{x}_{y}.tmp',f'raw/{x}_{y}.parquet'); return j,q.num_rows
with F.ThreadPoolExecutor(6) as ex:
    for j,n in ex.map(one,J): print(j,n,round(time.time()-t),flush=True)
print('DONE')
