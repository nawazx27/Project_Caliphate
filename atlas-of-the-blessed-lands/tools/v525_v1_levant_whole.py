"""Version 525 (Nawaz: "Make sure we have everything from this, especially the Libya portion. In the current v1", his Wikipedia Levant map).
Check found every green land inside V1 except three small Greek islands the atlas draws as land (CALIPH.extraLand, Natural Earth 10m):
Kastos (~4.9 km2, 20.91 E 38.57 N) and two Aegean islets (~2.0 km2 at 23.46 E 36.92 N, ~1.0 km2 at 23.88 E 36.84 N), plus a 0.01 km2
coastal sliver at 21.29 E 38.02 N. Greece is held whole in V1 (Version 428), so they are added (leave no area out).
Generic: every part of the listed countries (Natural Earth 10m, ne_10m_admin_0_countries.geojson) outside V1 is added. Run after v524.
DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, MultiPolygon, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: 0 if g.is_empty else abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
NE = json.load(open(os.path.join(HERE, 'ne_10m_admin_0_countries.geojson')))
NAMES = ['Greece', 'Turkey', 'Cyprus', 'Northern Cyprus', 'Egypt', 'Syria', 'Lebanon', 'Israel', 'Palestine', 'Jordan', 'Iraq']
NG = {f['properties']['ADMIN']: shape(f['geometry']).buffer(0) for f in NE['features'] if f['properties']['ADMIN'] in NAMES}
print('found', sorted(NG))
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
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
V = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in pl])
miss = []
for n, g in NG.items():
    d = g.difference(V)
    for q in getattr(d, 'geoms', [d]):
        if not q.is_empty and q.area > 0: miss.append(q); print(' missing', n, round(A(q), 3), 'km2 at', tuple(round(c, 3) for c in q.representative_point().coords[0]))
FILL = unary_union(miss).buffer(0.003)
near = [r for r in pl if Polygon(r[0]).envelope.intersects(FILL.buffer(0.05))]; far = [r for r in pl if r not in near]
X0 = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in near])
X = unary_union([X0, FILL]).buffer(0)
o = far + poly_out(X); old = C[k]['km2']; k2 = km2(o)
Y = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in o])
print(k, old, '->', k2, '| still outside:', {n: round(A(g.difference(Y)), 3) for n, g in NG.items()})
C[k] = {**C[k], 'polys': o, 'km2': k2}
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
