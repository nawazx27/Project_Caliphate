"""Version 540 (Nawaz, with a red line drawn on a screenshot of V1: "Bring the border up until there.", the line being a guide and not the border itself). Adds
tools/data/v540_albania.geojson (made by tools/v540_albania_trace.py: Albania up to Lezhe, Rreshen and Peshkopi) to V1 (CALIPH.shj) and V2 (CALIPH.me9), which held
only its south since Version 538, and corrects its row in both country lists.
As with earlier lands the line runs 0.003 degrees (about 300 m) outside. Only the parts it touches are redrawn; every other point stays.
Run tools/v386_areas_ellipsoid.py after."""
import json, os
from shapely.geometry import shape, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = os.path.join(P, 'src/caliph.json')
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
D = json.load(open(os.path.join(P, 'tools/data/v540_albania.geojson')))['features']; add = unary_union([shape(f['geometry']).buffer(.003, quad_segs=2).simplify(.0007) for f in D])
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
    row = [r for r in V['states'] if r['n'] == 'Albania']; assert len(row) == 1; row = row[0]; V['states'].remove(row); row['pct'] = round(D[0]['properties']['pct'])
    z = lambda r: r['km2'] * (r['pct'] or 0); V['states'].insert(next((i for i, r in enumerate(V['states']) if z(r) < z(row)), len(V['states'])), row)
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
