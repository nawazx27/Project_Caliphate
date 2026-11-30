"""Version 515 preview (Nawaz: "Is it practically good border?" -> option 1 -> "Preview option 1"). V2 (from its Version 511 shape, BASE env =
a caliph.json holding it) + the whole Kura basin above the Mingachevir dam as traced on terrain (tools/dev/kura_watershed.py ->
tools/data/v515_kura_basin.geojson): the Kura with the Aragvi, Ksani, Liakhvi, Alazani and Iori, so V2's edge in Georgia and Azerbaijan is the
Greater Caucasus crest (the Kura's watershed). On land only; small pockets filled. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
nd = lambda o: json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.%s)))" % o], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in nd('countries')['features'] if f.get('geometry')}
KURA = unary_union([shape(f['geometry']) for f in nd('rivers')['features'] if f['properties'].get('n') == 'Kura'])
BAS = shape(json.load(open(os.path.join(HERE, 'tools/data/v515_kura_basin.geojson')))['geometry']).buffer(0)
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
if os.environ.get('BASE'): C['arb'] = json.load(open(os.environ['BASE']))['arb']
polys = C['arb']['polys']; W = box(40, 39, 50, 44.5)
near = [i for i, r in enumerate(polys) if box(*Polygon(r[0]).bounds).intersects(W)]
V = unary_union([Polygon(polys[i][0], polys[i][1:]).buffer(0) for i in near])
LAND = unary_union([g for g in G.values() if g.intersects(W)])
add = BAS.intersection(LAND).difference(V)
add = unary_union([q for q in getattr(add, 'geoms', [add]) if q.geom_type == 'Polygon' and A(q) > 3])
N = unary_union([V, add]).buffer(0)
holes = [Polygon(h) for q in getattr(N, 'geoms', [N]) for h in q.interiors if A(Polygon(h)) < 2000]
if holes: print('pockets filled', round(sum(A(h) for h in holes)), 'km2'); N = unary_union([N] + holes)
N = shapely.set_precision(N, 0.001)
print('Kura inside:', round(100 * (1 - KURA.difference(N.buffer(0.005)).length / KURA.length), 2), '%')
for n in ['Georgia', 'Russia', 'Azerbaijan', 'Armenia', 'Türkiye']:
    a = A(N.difference(V).intersection(G[n]))
    if a > 1: print(' ', n, 'added', round(a), 'km2 | country inside V2 now', round(100 * A(N.intersection(G[n])) / A(G[n]), 1), '%')
new = [[[[round(a, 3), round(b, 3)] for a, b in orient(q, 1.0).exterior.coords]] + [[[round(a, 3), round(b, 3)] for a, b in h.coords] for h in orient(q, 1.0).interiors] for q in getattr(N, 'geoms', [N])]
C['arb']['polys'] = [r for i, r in enumerate(polys) if i not in near] + new
print('V2 +', round(A(N) - A(V)), 'km2')
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
