"""Version 548 (Nawaz, after the comparison of the maps of Wikipedia's "Megali Idea" with V1 and V2: "Add what's out"). Adds from tools/data/v538_megali_idea.geojson the land that is
still outside: to V1 (CALIPH.shj) the rest of southern Bulgaria, to V2 (CALIPH.me9) southern Bulgaria and the Bitola strip of North Macedonia. Each country's row is the share the
version then holds. The line runs 0.003 degrees (about 300 m) outside, as before; only the parts it touches are redrawn. Run tools/v386_areas_ellipsoid.py after."""
import json, os
from shapely.geometry import shape, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = os.path.join(P, 'src/caliph.json')
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
ALL = {f['properties']['c']: shape(f['geometry']).buffer(0) for f in json.load(open(os.path.join(P, 'tools/data/v538_megali_idea.geojson')))['features']}
ADD = {'shj': ['BG'], 'me9': ['MK', 'BG']}
import subprocess
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
NM = {'AL': 'Albania', 'MK': 'North Macedonia', 'BG': 'Bulgaria'}; C = json.load(open(F))
for k in ADD:
    add = unary_union([ALL[c].buffer(.003, quad_segs=2).simplify(.0007) for c in ADD[k]])
    V = C[k]; polys = [Polygon(r[0], r[1:]) for r in V['polys']]; hit = [i for i, p in enumerate(polys) if p.intersects(add)]
    X = unary_union([polys[i] for i in hit] + [add]); out = []
    for q in getattr(X, 'geoms', [X]):
        holes = [h for h in q.interiors if A(Polygon(h)) >= 5000]   # pockets made by the addition are filled
        q = orient(Polygon([(round(x, 3), round(y, 3)) for x, y in q.exterior.coords], [[(round(x, 3), round(y, 3)) for x, y in h.coords] for h in holes]), 1.0)
        if not q.is_valid: q = orient(max(getattr(q.buffer(0), 'geoms', [q.buffer(0)]), key=A), 1.0)
        out.append([[list(c) for i, c in enumerate(r.coords) if i == 0 or c != r.coords[i - 1]] for r in [q.exterior, *q.interiors]])
    print(k, 'parts redrawn', len(hit), 'of', len(polys), '->', len(out), '| valid', all(Polygon(r[0], r[1:]).is_valid for r in out))
    V['polys'] = [r for i, r in enumerate(V['polys']) if i not in hit]; V['polys'][min(hit):min(hit)] = out
    for c in ADD[k]:
        g = shape([f for f in geo['features'] if f['properties']['n'] == NM[c]][0]['geometry']).buffer(0); held = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in out]).intersection(g)
        V['states'] = [r for r in V['states'] if r['n'] != NM[c]]; row = dict([r for r in C['grm']['states'] if r['n'] == NM[c]][0]); row['pct'] = round(100 * A(held) / A(g)); print('  ', NM[c], row['pct'], '%', round(A(held)), 'km2')
        z = lambda r: r['km2'] * (r['pct'] or 0); V['states'].insert(next((i for i, r in enumerate(V['states']) if z(r) < z(row)), len(V['states'])), row)
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
