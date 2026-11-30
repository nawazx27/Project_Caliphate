"""Version 514 (Nawaz, his red stroke over V2's Caucasus edge: from the border up, along just above the Kura, and back down: "Borders up
until river"). Only the border under the Kura's stretch outside V2 (Borjomi, Gori, Tbilisi; ~43.05-44.93 E) is raised, to a line that follows the
river about 6 km above it: the river line buffered by 0.055 deg is swept straight down to V2's old border, on land. Everything else in V2 is
unchanged. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.affinity import translate
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
nd = lambda o: json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.%s)))" % o], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in nd('countries')['features'] if f.get('geometry')}
KURA = unary_union([shape(f['geometry']) for f in nd('rivers')['features'] if f['properties'].get('n') == 'Kura'])
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
polys = C['arb']['polys']; W = box(40, 39, 50, 44)
near = [i for i, r in enumerate(polys) if box(*Polygon(r[0]).bounds).intersects(W)]
V = unary_union([Polygon(polys[i][0], polys[i][1:]).buffer(0) for i in near])
out = KURA.difference(V)
print('Kura outside V2:', [round(v, 2) for v in out.bounds])
band = out.buffer(0.055)
sweep = unary_union([translate(band, 0, -k * 0.02) for k in range(60)])   # straight down, 1.2 deg
LAND = unary_union([g for g in G.values() if g.intersects(W)])
add = sweep.intersection(LAND).difference(V)
add = unary_union([q for q in getattr(add, 'geoms', [add]) if q.geom_type == 'Polygon' and q.buffer(0.002).intersects(V)])
N = unary_union([V, add]).buffer(0)
holes = [Polygon(h) for q in getattr(N, 'geoms', [N]) for h in q.interiors if A(Polygon(h)) < 500]
if holes: N = unary_union([N] + holes)
# Nawaz ("Fill and push", red stroke across the corner near Borjomi): the wedge between the old border and the raised stretch's west side is
# filled straight across (convex hull of V2 in the corner box), on land
CB = box(42.55, 41.2, 43.35, 41.95)
hull = N.intersection(CB).convex_hull
import numpy as np
rng = np.random.default_rng(514)
def rough(g):   # the straight hull edges made a little irregular, like a real border (about 1-2 km)
    c = np.array(g.exterior.segmentize(0.01).coords); n = len(c)
    k = np.convolve(rng.normal(0, 1, n + 8), np.ones(9) / 9, 'valid')[:n] * 0.03
    k[0] = k[-1] = 0
    return Polygon(np.c_[c[:, 0], c[:, 1] + k]).buffer(0)
N = unary_union([N, rough(hull).intersection(CB).intersection(LAND)]).buffer(0)
N = shapely.set_precision(N, 0.001)
print('Kura outside after:', round(KURA.difference(N.buffer(0.005)).length * 90, 2), 'km')
for n in ['Georgia', 'Russia', 'Azerbaijan']: print(' ', n, 'added', round(A(N.difference(V).intersection(G[n]))), 'km2')
new = [[[[round(a, 3), round(b, 3)] for a, b in orient(q, 1.0).exterior.coords]] + [[[round(a, 3), round(b, 3)] for a, b in h.coords] for h in orient(q, 1.0).interiors] for q in getattr(N, 'geoms', [N])]
C['arb']['polys'] = [r for i, r in enumerate(polys) if i not in near] + new
print('V2 +', round(A(N) - A(V)), 'km2')
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
