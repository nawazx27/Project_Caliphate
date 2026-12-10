"""Version 520 (Nawaz, with a screenshot circling the Gulf of Sidra corner: "Fill and push in v1"). V1 (shj) and V2 (arb) were cut on the 20th meridian
south of Benghazi, leaving a thin strip of the Libyan coast (about 19.92-20.0 E, 31.45-32.06 N, ~311 km2) outside, between the line and the sea.
That strip of land is added to V1, and to V2 too so that V1 stays inside V2. V3-V6 already hold it. The fill is clipped to V3 (me9) so V2 stays inside V3.
DIR env = project dir. Run v386_areas_ellipsoid.py after."""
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
B = box(19.0, 31.0, 20.6, 32.6)
def MPc(pl, bx):
    return unary_union([Polygon(r[0], r[1:]).buffer(0).intersection(bx) for r in pl if Polygon(r[0]).envelope.intersects(bx)])
V3 = MPc(C['me9']['polys'], B)
FILL = G['Libya'].intersection(box(19.8, 31.40, 20.02, 32.12)).buffer(0.003).intersection(V3.buffer(0.003))
print('fill area', round(A(FILL)))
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
for k in ['arb', 'shj']:
    # only rebuild polygons that touch the fill; keep the others as they are
    pl = C[k]['polys']; near = [r for r in pl if Polygon(r[0]).envelope.intersects(FILL.buffer(0.05))]; far = [r for r in pl if r not in near]
    X0 = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in near])
    X = unary_union([X0, FILL]).buffer(0)
    holes = [Polygon(h) for q in getattr(X, 'geoms', [X]) for h in q.interiors if A(Polygon(h)) < 5 and Polygon(h).intersects(B)]
    X = unary_union([X] + holes).buffer(0)
    o = far + poly_out(X); old = C[k]['km2']; k2 = km2(o)
    Y = MultiPolygon([Polygon(r[0], r[1:]) for r in o if Polygon(r[0]).envelope.intersects(B)]).buffer(0).intersection(B)
    print(k, old, '->', k2, '| added', round(A(Y.difference(X0.intersection(B)))), '| Libya strip still outside', round(A(G['Libya'].intersection(box(19.8,31.4,20.3,32.2)).difference(Y))))
    for r in C[k]['states']:
        if r['n'] == 'Libya': pass
    C[k] = {**C[k], 'polys': o, 'km2': k2}
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
