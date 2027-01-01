"""the closed gulfs and lagoons an outline holds on purpose (V1: Corinth, Manzala …): kept"""
from base import *; import pickle
from multiprocessing import Pool
C=json.load(open('cal561.json')); N=[f[2] for f in feats('geo2_v561.json')]; EX=outline(C['extraLand']['polys'])
def one(v):
    O=outline(C[v]['polys']); T=[g for g in N if g.intersects(O)]; b=O.bounds; d=shapely.difference(O,shapely.unary_union([shapely.make_valid(shapely.clip_by_rect(g,*b)) for g in T+[EX]]))
    o=[]
    for p in shapely.get_parts(d):
        if p.geom_type!='Polygon' or p.area<1e-4: continue
        e=shapely.buffer(p,-.008,quad_segs=2)
        for q in shapely.get_parts(shapely.intersection(shapely.buffer(e,.0125,quad_segs=2),p)) if not e.is_empty else []:
            if q.geom_type=='Polygon' and q.area*12391*np.cos(np.radians(q.centroid.y))>50: o.append(q)
    return v,o
if __name__=='__main__':
    with Pool(3) as p: r=dict(p.map(one,('shj','me9'),chunksize=1))
    for v,o in r.items(): print(v,len(o),sorted([(round(q.area*12391*np.cos(np.radians(q.centroid.y))),round(q.centroid.x,1),round(q.centroid.y,1)) for q in o],reverse=True)[:30])
    pickle.dump(r,open('seaparts.pkl','wb'))
