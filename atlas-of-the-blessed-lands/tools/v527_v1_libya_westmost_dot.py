"""Version 527 (Nawaz: "18.44° E", previewed, then "just move it to the furthest green dot and push").
V1's due north-south Libyan edge moved from 18.43 E to 18.441 E, the longitude of the furthest-west green dot on Libyan land of his
Wikipedia Levant map (18.4415 E, 30.449 N, near the Gulf of Sidra coast); rounded down to the 0.001 deg grid of the outlines so that dot
stays just inside (~45 m). V1 land west of the line between 18 and 34 N (only Libya lies there) is cut away (~1,000 km2).
Run on Version 526 (after tools/v526_v1_back_to_1843.py). LON env overrides. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
P = os.environ.get('DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); LON = float(os.environ.get('LON', '18.441'))
A = lambda g: 0 if g.is_empty else abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
CUT = box(10.0, 18.0, LON, 34.0)
def poly_out(X):
    X = shapely.set_precision(X.buffer(0), 0.001); o = []
    for q in getattr(X, 'geoms', [X]):
        if q.geom_type != 'Polygon' or A(q) < 0.005: continue
        q = orient(Polygon(q.exterior, [h for h in q.interiors if A(Polygon(h)) >= 100]), 1.0)
        o.append([[[round(u_, 3), round(v_, 3)] for u_, v_ in rr.coords] for rr in [q.exterior, *q.interiors]])
    return o
def km2(o):
    return int(subprocess.check_output(['node', '-e', """const d3=require('./node_modules/d3'),fs=require('fs');const C=JSON.parse(fs.readFileSync(0));
const s=r=>{const a=d3.geoArea({type:'Polygon',coordinates:[r]});return Math.min(a,4*Math.PI-a)};
process.stdout.write(String(Math.round(C.reduce((t,p)=>t+s(p[0])-p.slice(1).reduce((h,r)=>h+s(r),0),0)*6371.0088**2)))"""], cwd=P, input=json.dumps(o).encode()))
k = 'shj'; pl = C[k]['polys']
near = [r for r in pl if Polygon(r[0]).envelope.intersects(CUT)]; far = [r for r in pl if r not in near]
X0 = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in near])
print('removed', round(A(X0.intersection(CUT))), 'km2')
o = far + poly_out(X0.difference(CUT)); old = C[k]['km2']; k2 = km2(o)
print(k, old, '->', k2)
C[k] = {**C[k], 'polys': o, 'km2': k2}
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
