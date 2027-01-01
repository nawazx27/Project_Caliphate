"""which countries each outline holds whole, in part, or not at all; the parts kept as shapes -> part.pkl; sea inside outlines -> printed"""
from base import *; import pickle,time
from multiprocessing import Pool
t0=time.time(); F=feats('geo2_v561.json'); C=json.load(open('cal561.json')); K=('shj','me9','grm','tib','sup'); R=.004
PG=lambda g: shapely.unary_union([p for p in shapely.get_parts(g) if p.geom_type in('Polygon','MultiPolygon') and p.area>0])
km=lambda g:0 if g.is_empty else g.area*12391*np.cos(np.radians(g.centroid.y))
def core(D): 
    E=shapely.buffer(shapely.simplify(D,.0003),-R,quad_segs=2); return E if E.is_empty else shapely.buffer(E,R*2,quad_segs=2)
def one(a):
    v,i=a; O=OO[v]; c=F[i][2]
    if not O.intersects(c): return v,i,0,None
    bx=shapely.bounds(c); D=PG(shapely.difference(c,O)); o=core(D)
    if o.is_empty: return v,i,1,None
    I=PG(shapely.intersection(c,O)); n=core(I)
    if n.is_empty: return v,i,0,None
    OUT=PG(shapely.intersection(D,o)); IN=PG(shapely.difference(c,OUT)); n=core(IN); OUT=PG(shapely.union(OUT,shapely.difference(IN,n))); return v,i,2,OUT
OO={v:outline(C[v]['polys']) for v in K}
if __name__=='__main__':
    J=[(v,i) for v in K for i in range(len(F))]; J.sort(key=lambda a:-shapely.get_num_coordinates(F[a[1]][2]))
    with Pool(4) as p: r=p.map(one,J,chunksize=4)
    pickle.dump(([(f[0],f[1]) for f in F],r),open('part.pkl','wb')); print(round(time.time()-t0),'s')
    for v in K:
        print(v,'whole',sum(a[2]==1 for a in r if a[0]==v),'| part:',', '.join(f"{F[a[1]][1]} (out {km(a[3]):.0f} of {km(F[a[1]][2]):.0f})" for a in r if a[0]==v and a[2]==2))
