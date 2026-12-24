"""Version 539 (Nawaz, on Version 538: "Add North Macedonia."). North Macedonia whole in V1 (CALIPH.shj) and V2 (CALIPH.me9), which since Version 538 held only
its Bitola strip; its row in both country lists becomes "all of it". Southern Albania and southern Bulgaria (Version 538) stay as they are.
As with earlier whole countries the line runs 0.003 degrees (about 300 m) outside the border. Only the parts it touches are redrawn; every other point stays.
Run tools/v386_areas_ellipsoid.py after."""
import json, os, subprocess
from shapely.geometry import shape, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = os.path.join(P, 'src/caliph.json'); NAME = 'North Macedonia'
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
L = [shape(f['geometry']).buffer(0) for f in geo['features'] if f['properties']['n'] == NAME]; assert len(L) == 1; add = L[0].buffer(.003)
C = json.load(open(F))
for k in ('shj', 'me9'):
    V = C[k]; polys = [Polygon(r[0], r[1:]) for r in V['polys']]; hit = [i for i, p in enumerate(polys) if p.intersects(add)]
    X = unary_union([polys[i] for i in hit] + [add]); out = []
    for q in getattr(X, 'geoms', [X]):
        holes = [h for h in q.interiors if A(Polygon(h)) >= 5000]   # pockets made by the addition are filled
        q = orient(Polygon([(round(x, 3), round(y, 3)) for x, y in q.exterior.coords], [[(round(x, 3), round(y, 3)) for x, y in h.coords] for h in holes]), 1.0)
        if not q.is_valid: q = orient(max(getattr(q.buffer(0), 'geoms', [q.buffer(0)]), key=A), 1.0)
        out.append([[list(c) for i, c in enumerate(r.coords) if i == 0 or c != r.coords[i - 1]] for r in [q.exterior, *q.interiors]])
    print(k, 'parts redrawn', len(hit), 'of', len(polys), '->', len(out), '| valid', all(Polygon(r[0], r[1:]).is_valid for r in out))
    V['polys'] = [r for i, r in enumerate(V['polys']) if i not in hit]; V['polys'][min(hit):min(hit)] = out
    row = [r for r in V['states'] if r['n'] == NAME]; assert len(row) == 1; row = row[0]; V['states'].remove(row); row['pct'] = 100
    z = lambda r: r['km2'] * (r['pct'] or 0); V['states'].insert(next((i for i, r in enumerate(V['states']) if z(r) < z(row)), len(V['states'])), row)
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
