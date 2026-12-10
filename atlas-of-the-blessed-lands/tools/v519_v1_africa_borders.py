"""Version 519 (Nawaz, after the Version 518 previews: "keep all the modern borders of the countries in Africa and keep the Horn of Africa intact. Leave Egypt and its
extension into Libya as the current V1"). Run after tools/v518_v1_horn_whole.py. Applied with UGANDA=out ("Remove Uganda", then "push this one"). In Africa V1 (shj) keeps to modern country borders: the pieces it held
of Chad, the Central African Republic, DR Congo and Kenya are taken out (UGANDA env: 'whole' (default) takes Uganda whole, so the Nile from Lake
Victoria, Lake Albert and the Albert Nile stay in; 'out' takes it out). Lake Albert with its DR Congo shore land (the Version 210 standing rule) stays with 'whole'; with 'out' it goes too (it would be cut off).
Egypt, Libya's part, Sudan, South Sudan and the Horn (Djibouti, Eritrea, Ethiopia, Somalia, Somaliland) are untouched. DIR env = project dir.
Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, MultiPolygon, Polygon, Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE; UG = os.environ.get('UGANDA', 'whole')
A = lambda g: 0 if g.is_empty else abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
D = lambda f: unary_union([shape(x['geometry']) for x in json.load(open(os.path.join(P, 'tools/data', f)))['features']]).buffer(0)
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
MP = lambda pl: MultiPolygon([Polygon(r[0], r[1:]) for r in pl]).buffer(0)
V = MP(C['shj']['polys']); V2 = MP(C['arb']['polys'])
LA = unary_union([D('lake_albert_drc.geojson'), D('lake_albert_border150.geojson')]).buffer(0.003)
CUT = ['Chad', 'Central African Rep.', 'DR Congo', 'Kenya'] + (['Uganda'] if UG == 'out' else [])
for n in CUT + ['Uganda']: print('  before', n, round(A(G[n].intersection(V))), 'km2 in V1')
X = V.difference(unary_union([G[n] for n in CUT])).buffer(0)
X = unary_union([q for q in getattr(X, 'geoms', [X]) if A(q) > 20 or not q.intersects(unary_union([G[n] for n in CUT]).buffer(0.01))]).buffer(0)
KEEP = ['Egypt', 'Sudan', 'South Sudan', 'Ethiopia', 'Somalia', 'Somaliland', 'Djibouti', 'Eritrea']
X = unary_union([X] + ([LA] if UG == 'whole' else []) + [G[n].buffer(0.001).intersection(V2.buffer(0.003)) for n in KEEP] + ([G['Uganda'].buffer(0.002).intersection(V2.buffer(0.003))] if UG == 'whole' else [])).buffer(0)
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
old = C['shj']['km2']
C['shj'] = {**C['shj'], 'polys': o, 'km2': km, 'states': sorted(rws, key=lambda r: -r['km2'] * r['pct'])}
print('UGANDA', UG, '| shj', old, '->', km, '| removed', round(A(V.difference(Y))), '| added', round(A(Y.difference(V))))
for n in CUT + ['Uganda', 'Egypt', 'Libya', 'Sudan', 'South Sudan', 'Ethiopia', 'Somalia', 'Somaliland', 'Djibouti', 'Eritrea']:
    print('  after', n, round(A(G[n].intersection(Y))), 'of', round(A(G[n])))
print('  Lake Albert + DRC shore inside', round(100 * A(LA.intersection(Y.buffer(0.001))) / A(LA), 2), '% | V1 outside V2', round(A(Y.difference(V2.buffer(0.003)))))
cl = Y.buffer(0.45).buffer(-0.45).difference(Y)
print('  closing pockets', {n: round(A(cl.intersection(G[n]))) for n in G if A(cl.intersection(G[n])) > 300})
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
