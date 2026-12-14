"""Version 523 (Nawaz: "Preview with the line at 18.43", then "Push"). Run AFTER tools/v522_v1_levant_libya.py.
V1's due north-south Libyan edge (Version 522, 18.483 E) moved ~5 km west to 18.43 E, so that the last 9 edge dots of the traced green of
his Wikipedia Levant map (between 29.95 and 30.5 N, at 18.44-18.48 E) are inside too: all 33,447 green dots on Libyan land are now in V1.
All of Libya east of 18.43 E is in V1 (~4,900 km2 more). As Sidr (18.27 E) stays outside. V2 (me9) already holds all of Libya.
LON env overrides the meridian. DIR env = project dir. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess, shapely
from shapely.geometry import shape, MultiPolygon, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.environ.get('DIR') or HERE
A = lambda g: 0 if g.is_empty else abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
G = {f['properties']['n']: shape(f['geometry']).buffer(0) for f in geo['features'] if f.get('geometry')}
F_ = os.path.join(P, 'src/caliph.json'); C = json.load(open(F_))
import math
# Nawaz: "I meant straight angle like 90 degree": the edge is a meridian (due north-south, at a right angle to the parallels),
# 18.483 E, where the traced green edge meets the Gulf of Sidra coast; it holds all of the traced green (which slants east to 19.08 E at the Chad border)
LON = float(os.environ.get('LON', '18.43'))  # Version 523 preview: moved ~5 km west so the last 9 edge dots of the traced green are in
WEST = [(LON, t) for t in [34.0 - 0.02 * i for i in range(801)]]
EAST = Polygon(WEST + [(26.5, 18.0), (26.5, 34.0)])
B = box(17.5, 18.0, 26.5, 34.0)
FILL = G['Libya'].intersection(EAST).buffer(0.003).intersection(G['Libya'].buffer(0.003))
print('Libya east of the line', round(A(G['Libya'].intersection(EAST))))
def poly_out(X):
    X = shapely.set_precision(X.buffer(0), 0.001); o = []
    for q in getattr(X, 'geoms', [X]):
        if q.geom_type != 'Polygon' or A(q) < 0.02: continue
        q = orient(Polygon(q.exterior, [h for h in q.interiors if A(Polygon(h)) >= 100]), 1.0)
        o.append([[[round(u_, 3), round(v_, 3)] for u_, v_ in rr.coords] for rr in [q.exterior, *q.interiors]])
    return o
def km2(o):
    return int(subprocess.check_output(['node', '-e', """const d3=require('./node_modules/d3'),fs=require('fs');const C=JSON.parse(fs.readFileSync(0));
const s=r=>{const a=d3.geoArea({type:'Polygon',coordinates:[r]});return Math.min(a,4*Math.PI-a)};
process.stdout.write(String(Math.round(C.reduce((t,p)=>t+s(p[0])-p.slice(1).reduce((h,r)=>h+s(r),0),0)*6371.0088**2)))"""], cwd=P, input=json.dumps(o).encode()))
k = 'shj'
pl = C[k]['polys']; near = [r for r in pl if Polygon(r[0]).envelope.intersects(FILL.buffer(0.05))]; far = [r for r in pl if r not in near]
X0 = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in near])
X = unary_union([X0, FILL]).buffer(0)
holes = [Polygon(h) for q in getattr(X, 'geoms', [X]) for h in q.interiors if A(Polygon(h)) < 50]
X = unary_union([X] + holes).buffer(0)
o = far + poly_out(X); old = C[k]['km2']; k2 = km2(o)
Y = MultiPolygon([Polygon(r[0], r[1:]) for r in o if Polygon(r[0]).envelope.intersects(B)]).buffer(0)
print(k, old, '->', k2, '| added', round(A(Y.intersection(B).difference(X0))), '| Libya east of the line still outside', round(A(G['Libya'].intersection(EAST).difference(Y))))
V2 = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in C['me9']['polys'] if Polygon(r[0]).envelope.intersects(B)])
print('new V1 land here outside V2:', round(A(Y.intersection(B).difference(V2.buffer(0.003)))))
C[k] = {**C[k], 'polys': o, 'km2': k2}
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
