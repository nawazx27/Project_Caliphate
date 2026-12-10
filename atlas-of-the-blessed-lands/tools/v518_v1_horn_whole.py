"""Version 518 preview (Nawaz: "V1 preview https://en.wikipedia.org/wiki/Horn_of_Africa"). Wikipedia: the Horn of Africa "is composed of Somalia,
Djibouti, Ethiopia, Eritrea, and the partially recognised state of Somaliland" (broader definitions, "not common", add parts or all of Kenya and Sudan;
Sudan is already whole in V1, Kenya is not added). Each of the five is taken WHOLE into V1 (shj), with its islands; all lie inside V2 already.
CTRY env overrides the list. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, MultiPolygon, Polygon, Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
MP = lambda pl: MultiPolygon([Polygon(r[0], r[1:]) for r in pl]).buffer(0)
CT = os.environ.get('CTRY', 'Djibouti,Eritrea,Ethiopia,Somalia,Somaliland').split(',')
V = MP(C['shj']['polys']); V2 = MP(C['arb']['polys'])
for n in CT: print('  before', n, round(A(G[n].difference(V.buffer(0.002)))), 'km2 outside V1')
X = unary_union([V] + [G[n].buffer(0.003).intersection(V2.buffer(0.003)) for n in CT]).buffer(0)
holes = [Polygon(h) for q in getattr(X, 'geoms', [X]) for h in q.interiors if 0.5 < A(Polygon(h)) < 5000 and Polygon(h).representative_point().x > 20]
X = unary_union([X] + holes).buffer(0)
X = shapely.set_precision(X, 0.001); o = []
for q in getattr(X, 'geoms', [X]):
    if q.geom_type != 'Polygon' or A(q) < 0.02: continue
    q = orient(Polygon(q.exterior, [h for h in q.interiors if A(Polygon(h)) >= 100]), 1.0)
    o.append([[[round(u_, 3), round(v_, 3)] for u_, v_ in rr.coords] for rr in [q.exterior, *q.interiors]])
km = int(subprocess.check_output(['node', '-e', """const d3=require('./node_modules/d3'),fs=require('fs');const C=JSON.parse(fs.readFileSync(0));
const s=r=>{const a=d3.geoArea({type:'Polygon',coordinates:[r]});return Math.min(a,4*Math.PI-a)};
process.stdout.write(String(Math.round(C.reduce((t,p)=>t+s(p[0])-p.slice(1).reduce((h,r)=>h+s(r),0),0)*6371.0088**2)))"""], cwd=P, input=json.dumps(o).encode()))
Y = MP(o); rws = []
for f in geo['features']:
    if not f.get('geometry'): continue
    g_ = G[f['properties']['n']]
    if g_.area and g_.intersects(Y):
        pct = round(100 * g_.intersection(Y).area / g_.area)
        if pct >= 1: rws.append({'id': f['id'], 'n': f['properties']['n'], 'km2': round(A(g_)), 'pct': pct})
old = C['shj']['km2']; NEW = Y.difference(V)
C['shj'] = {**C['shj'], 'polys': o, 'km2': km, 'states': sorted(rws, key=lambda r: -r['km2'] * r['pct'])}
print('shj', old, '->', km, '| added', round(A(NEW)), 'km2')
for n in CT: print('  after', n, round(A(G[n].difference(Y.buffer(0.002)))), 'km2 outside V1')
print('  V1 outside V2', round(A(Y.difference(V2.buffer(0.003)))), 'km2')
for n_, p in {'Mogadishu': (45.34, 2.04), 'Hargeisa': (44.06, 9.56), 'Berbera': (45.01, 10.44), 'Kismayo': (42.54, -0.36), 'Ras Hafun': (51.27, 10.44),
              'Cape Guardafui': (51.26, 11.8), 'Harar': (42.12, 9.31), 'Jijiga': (42.8, 9.35), 'Gode': (43.55, 5.95), 'Socotra (Yemen)': (53.9, 12.5)}.items():
    print('  ', n_, Y.contains(Point(p)))
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
