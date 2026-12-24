"""Version 536 (Nawaz: "Add North Macedonia as well."). North Macedonia whole added to V2 (CALIPH.me9), and its row to V2's country list (copied from V3's).
Only North Macedonia, beside Bulgaria (Version 535): the other Balkan states of Version 531 stay out (Version 532). As with earlier whole countries the line runs 0.003 degrees
(about 300 m) outside the border. Unlike tools/v483_v2_whole_country.py, only the parts of V2 that it touches are redrawn and nothing is
snapped again, so the rest of the line keeps every point it had. Run tools/v386_areas_ellipsoid.py after."""
import json, os, subprocess
from shapely.geometry import shape, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = os.path.join(P, 'src/caliph.json')
NAME = 'North Macedonia'
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
L = [shape(f['geometry']).buffer(0) for f in geo['features'] if f['properties']['n'] == NAME]; assert len(L) == 1; L = L[0]
C = json.load(open(F)); V = C['me9']; add = L.buffer(0.003)
polys = [Polygon(r[0], r[1:]) for r in V['polys']]; hit = [i for i, p in enumerate(polys) if p.intersects(add)]
X = unary_union([polys[i] for i in hit] + [add]); parts = list(getattr(X, 'geoms', [X])); out = []
for q in parts:
    holes = [h for h in q.interiors if A(Polygon(h)) >= 5000]   # pockets made by the addition are filled
    q = orient(Polygon([(round(x, 3), round(y, 3)) for x, y in q.exterior.coords], [[(round(x, 3), round(y, 3)) for x, y in h.coords] for h in holes]), 1.0)
    rr = [[list(c) for i, c in enumerate(r.coords) if i == 0 or c != r.coords[i - 1]] for r in [q.exterior, *q.interiors]]; out.append(rr)
print('parts of V2 redrawn:', len(hit), 'of', len(polys), '->', len(out), '| valid:', [Polygon(r[0], r[1:]).is_valid for r in out])
V['polys'] = [r for i, r in enumerate(V['polys']) if i not in hit]; V['polys'][min(hit):min(hit)] = out
if not any(r['n'] == NAME for r in V['states']):
    row = [dict(r) for r in C['grm']['states'] if r['n'] == NAME]; assert len(row) == 1
    V['states'] = sorted(V['states'] + row, key=lambda r: -r['km2'] * r['pct']); print('row added:', row)
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
