"""Version 510 preview (run with KEY=tib for V6, his choice) (Nawaz, after the Qaf check of 'the Turks' homeland': "Preview on v5"). V5 (grm) + the original homeland of the Turks:
all of Mongolia (the Orkhon valley and Ötüken, where the Orkhon inscriptions first name the Turks) and Russia's Altai Republic (Gorno-Altay,
RU-AL from Natural Earth admin-1 at $A1), which joins Mongolia to V5's Kazakh Altai. V6 and V7 are not changed (V6 is rebuilt from V5 only when
asked). DIR env = project dir; A1 env = Natural Earth admin-1 geojson. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
AL = [shape(f['geometry']).buffer(0) for f in json.load(open(os.environ['A1']))['features'] if f['properties'].get('iso_3166_2') == 'RU-AL'][0]
AL = AL.intersection(G['Russia'].buffer(0.02))   # on the base map's Russia
ADD = unary_union([G['Mongolia'], AL]).buffer(0)
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
KEY = os.environ.get('KEY', 'grm')   # 'tib' = V6 (Nawaz: "I meant v6")
polys = C[KEY]['polys']; W = ADD.buffer(0.3)
near = [i for i, r in enumerate(polys) if box(*Polygon(r[0]).bounds).intersects(W) and Polygon(r[0], r[1:]).buffer(0).intersects(W)]
V = unary_union([Polygon(polys[i][0], polys[i][1:]).buffer(0) for i in near])
print('Mongolia', round(A(G['Mongolia'])), 'km2 | Altai Republic', round(A(AL)), 'km2 | touches V5:', ADD.buffer(0.01).intersects(V))
N = unary_union([V, ADD]).buffer(0)
holes = [Polygon(h) for q in getattr(N, 'geoms', [N]) for h in q.interiors if A(Polygon(h)) < 500]
if holes: print('slivers filled', round(sum(A(h) for h in holes), 1), 'km2'); N = unary_union([N] + holes)
N = shapely.set_precision(N, 0.001)
new = [[[[round(a, 3), round(b, 3)] for a, b in orient(q, 1.0).exterior.coords]] + [[[round(a, 3), round(b, 3)] for a, b in h.coords] for h in orient(q, 1.0).interiors] for q in getattr(N, 'geoms', [N])]
C[KEY]['polys'] = [r for i, r in enumerate(polys) if i not in near] + new
print(KEY, '+', round(A(N) - A(V)), 'km2')
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
