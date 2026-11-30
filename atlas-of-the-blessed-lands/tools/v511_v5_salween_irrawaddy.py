"""Version 511 preview (Nawaz: "Preview adding the Salween and Irrawaddy headwaters to v5"). The parts of the Salween basin (above Mae Sam Laep)
and the Irrawaddy basin (above Pyay) that lie outside V5 (grm) are added to it, on land, so V5 holds both rivers from their sources. Basins from
tools/dev/salween_irrawaddy_watershed.py (Mapzen terrain, zoom 6, ~2.3 km cells; edges are approximate to a few km) in
tools/data/v511_salween_irrawaddy_basins.geojson. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
B = {f['properties']['name']: shape(f['geometry']).buffer(0) for f in json.load(open(os.path.join(HERE, 'tools/data/v511_salween_irrawaddy_basins.geojson')))['features']}
BOX = box(88, 14, 104, 35); LAND = unary_union([g for g in G.values() if g.intersects(BOX)])
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
polys = C['grm']['polys']
near = [i for i, r in enumerate(polys) if box(*Polygon(r[0]).bounds).intersects(BOX)]
V = unary_union([Polygon(polys[i][0], polys[i][1:]).buffer(0) for i in near])
add = []
for nm, b in B.items():
    o = b.intersection(LAND).difference(V)
    o = unary_union([q for q in getattr(o, 'geoms', [o]) if q.geom_type == 'Polygon' and A(q) > 5])
    by = {n: round(A(o.intersection(g))) for n, g in G.items() if g.intersects(BOX) and A(o.intersection(g)) > 50}
    print(f'{nm}: {round(A(b))} km2, outside V5 {round(A(o))} km2 by country {by}'); add.append(o)
N = unary_union([V] + add).buffer(0)
holes = [Polygon(h) for q in getattr(N, 'geoms', [N]) for h in q.interiors if A(Polygon(h)) < 1500]
if holes: print('gaps filled', round(sum(A(h) for h in holes)), 'km2'); N = unary_union([N] + holes)
N = unary_union([q for q in getattr(N, 'geoms', [N]) if A(q) > 1 or not q.intersects(BOX)])
N = shapely.set_precision(N, 0.001)
new = [[[[round(a, 3), round(b, 3)] for a, b in orient(q, 1.0).exterior.coords]] + [[[round(a, 3), round(b, 3)] for a, b in h.coords] for h in orient(q, 1.0).interiors] for q in getattr(N, 'geoms', [N])]
C['grm']['polys'] = [r for i, r in enumerate(polys) if i not in near] + new
print('V5 +', round(A(N) - A(V)), 'km2')
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
