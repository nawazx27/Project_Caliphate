"""Version 513 preview (Nawaz, a phone screenshot of V2 with its Caucasus edge circled in red: "Push this shape upward until you have the entire
river inside"). The river is the Kura (Mtkvari), which V2 left outside through Georgia (Borjomi, Gori, Tbilisi; ~43.05-44.93 E, up to 42.06 N).
Then ("I meant the entire exact shape") the whole circled edge, from the Black Sea to the Caspian with the Derbent lobe, is moved north as one
piece by DY (no taper), and the moved copy is joined to V2 on land. DY is the least
(0.05 deg steps) that puts the whole Kura line inside. Nothing else in V2 changes. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, math, shapely, numpy as np
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
nd = lambda o: json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.%s)))" % o], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in nd('countries')['features'] if f.get('geometry')}
KURA = unary_union([shape(f['geometry']) for f in nd('rivers')['features'] if f['properties'].get('n') == 'Kura'])
ZONE = box(41.0, 40.0, 49.5, 44.5); LAND = unary_union([g for g in G.values() if g.intersects(ZONE)])
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
polys = C['arb']['polys']; W = ZONE.buffer(0.5)
near = [i for i, r in enumerate(polys) if box(*Polygon(r[0]).bounds).intersects(W)]
V = unary_union([Polygon(polys[i][0], polys[i][1:]).buffer(0) for i in near])
def w(x):   # Nawaz, third answer: "From here just push borders in between to take it in": the stretch between the Black Sea and the Derbent
    # lobe moves up as one piece; the lobe stays where it is (the shift eases to 0 between 47.0 and 47.8 E, the dip before the lobe)
    x = np.asarray(x, dtype=float); f = np.clip((47.8 - x) / 0.8, 0, 1)
    return (1 - np.cos(np.pi * f)) / 2
def moved(dy):
    piece = V.intersection(box(41.3, 40.0, 49.5, 43.0)).segmentize(0.01)
    sh = shapely.transform(piece, lambda c: np.c_[c[:, 0], c[:, 1] + dy * w(c[:, 0])])
    return unary_union([V, sh.buffer(0).intersection(LAND)]).buffer(0)
dy = 0.0
while True:
    dy = round(dy + 0.05, 2); N = moved(dy)
    o = KURA.difference(N.buffer(0.005))
    if o.length < 1e-4 or dy > 2.0: break
print('DY', dy, 'deg | Kura outside after:', round(o.length * 90, 2), 'km')
holes = [Polygon(h) for q in getattr(N, 'geoms', [N]) for h in q.interiors if A(Polygon(h)) < 2000]
if holes: N = unary_union([N] + holes)
N = shapely.set_precision(N, 0.001)
for n in ['Georgia', 'Russia']: print(' ', n, 'land added', round(A(N.difference(V).intersection(G[n]))), 'km2')
new = [[[[round(a, 3), round(b, 3)] for a, b in orient(q, 1.0).exterior.coords]] + [[[round(a, 3), round(b, 3)] for a, b in h.coords] for h in orient(q, 1.0).interiors] for q in getattr(N, 'geoms', [N])]
C['arb']['polys'] = [r for i, r in enumerate(polys) if i not in near] + new
print('V2 +', round(A(N) - A(V)), 'km2')
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
