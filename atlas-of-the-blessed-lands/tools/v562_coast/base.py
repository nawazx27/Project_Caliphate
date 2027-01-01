import json,shapely,numpy as np
from shapely.geometry import Polygon,MultiPolygon
RT='/home/user/Project_Caliphate/atlas-of-the-blessed-lands/'
def arcs(path):
    g=json.load(open(path)); s=g['transform']['scale']; t=g['transform']['translate']; return g,[np.cumsum(np.array(a),0)*s+t for a in g['arcs']]
def PO(g): return g if g.geom_type in('Polygon','MultiPolygon') else shapely.unary_union([q for p in shapely.get_parts(g) for q in (shapely.get_parts(p) if p.geom_type=='MultiPolygon' else [p]) if q.geom_type=='Polygon' and q.area>0])
def feats(path,obj='countries'):
    g,A=arcs(path); out=[]
    ring=lambda ix: np.concatenate([(A[i] if i>=0 else A[~i][::-1])[(0 if j==0 else 1):] for j,i in enumerate(ix)])
    for q in g['objects'][obj]['geometries']:
        P=[q['arcs']] if q.get('type')=='Polygon' else q.get('arcs') or []; ps=[]
        for p in P:
            rs=[ring(r) for r in p]
            if len(rs[0])>=4: ps.append(Polygon(rs[0],[r for r in rs[1:] if len(r)>=4]))
        out.append((q.get('id'),q['properties']['n'],PO(shapely.make_valid(MultiPolygon(ps)))))
    return out
def outline(polys): return PO(shapely.unary_union([shapely.make_valid(Polygon(p[0],[r for r in p[1:] if len(r)>=4])) for p in polys if len(p[0])>=4]))
