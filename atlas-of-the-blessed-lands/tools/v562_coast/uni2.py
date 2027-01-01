"""per 10-degree box: union of the OSM land pieces touching it, clipped to the box; straight cell edges inside dissolved; points kept to 5 m; -> box/x_y.wkb"""
import pyarrow.parquet as pq,glob,os,shapely,time,numpy as np
from multiprocessing import Pool
H=sorted(tuple(map(int,os.path.basename(f)[:-8].split('_'))) for f in glob.glob('raw/*.parquet')); HS=set(H); ld=lambda f:pq.read_table(f,columns=['id','geometry'])
def one(j):
    x,y=j; fs=[f'raw/{a}_{b}.parquet' for a in(x-10,x) for b in(y-10,y) if (a,b) in HS]+[f for f in(f'raw2/v_{x}_{y}.parquet',f'raw2/h_{x}_{y}.parquet') if os.path.exists(f)]
    if (x-10,y) in HS and (x,y-10) not in HS: fs+=glob.glob(f'raw2/h_{x-10}_{y}.parquet')
    if (x,y-10) in HS and (x-10,y) not in HS: fs+=glob.glob(f'raw2/v_{x}_{y-10}.parquet')
    D={}
    for f in fs:
        q=ld(f); D.update(zip(q['id'].to_pylist(),q['geometry'].to_pylist()))
    g=shapely.from_wkb(np.array(list(D.values()),object))
    if x>=180: b=shapely.bounds(g)[:,0]<0; g[b]=shapely.transform(g[b],lambda a:a+[360,0])
    B=shapely.box(x,y,x+10,y+10); g=g[shapely.intersects(B,g)]; big=shapely.get_num_coordinates(g)>40; g[big]=shapely.simplify(g[big],5/111320); iv=~shapely.is_valid(g); g[iv]=shapely.make_valid(g[iv])
    u=shapely.unary_union(g); u=shapely.clip_by_rect(u,x,y,x+10,y+10); u=u if u.is_valid else shapely.make_valid(u); open(f'box/{x}_{y}.wkb','wb').write(shapely.to_wkb(u)); return shapely.get_num_geometries(u),shapely.get_num_coordinates(u)
if __name__=='__main__':
    t=time.time(); H.sort(key=lambda j:-os.path.getsize('raw/%d_%d.parquet'%j))
    with Pool(4) as p: r=list(p.imap_unordered(one,H))
    print(len(r),sum(a for a,b in r),'land pieces',sum(b for a,b in r),'points DONE',round(time.time()-t))
