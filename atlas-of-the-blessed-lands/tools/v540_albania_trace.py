"""Version 540 (Nawaz, on a phone screenshot of V1 with a red line across northern Albania, reference/v540_albania_redline.jpg: "Bring the border up until there."
and then "The red line that I drew on the map is for reference. Don't make the border a straight line like I did."). Works out the part of Albania up to that line
and writes tools/data/v540_albania.geojson. The screenshot was placed by fitting V1's own drawn line to V1 (median 0.7 km off): RED below is that line,
from the coast above Lezhe to the corner where Albania, Kosovo and North Macedonia meet.
The border follows present-day boundaries: every one of Albania's local units (Overture Maps 2026-12-16.0, OpenStreetMap) with three tenths or more of its land south
of the red line is in whole. Notches narrower than about 6 km between them are closed, and the last 6 km run up to the corner itself, where the red line ends."""
import json, os, subprocess, shapely, pyarrow.dataset as ds, pyarrow.fs as pafs
from shapely.geometry import shape, mapping, Polygon, box
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
RED = [(18.9, 41.83), (19.66, 41.835), (19.80, 41.829), (20.28, 41.830), (20.416, 41.839), (20.485, 41.852), (20.569, 41.8735), (21.3, 41.8735)]
SOUTH = Polygon(RED + [(21.3, 39), (18.9, 39)])
fld = lambda k: ds.field('bbox', k)
t = ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division_area/', filesystem=pafs.S3FileSystem(anonymous=True, region='us-west-2'), format='parquet').to_table(columns=['names', 'geometry'], filter=(fld('xmin') < 21.2) & (fld('xmax') > 19) & (fld('ymin') < 42.8) & (fld('ymax') > 39.5) & (ds.field('country') == 'AL') & (ds.field('subtype') == 'locality')).to_pylist()
U = [(r['names']['primary'], shapely.make_valid(shapely.from_wkb(r['geometry']))) for r in t]
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
L = {n: shape([f for f in geo['features'] if f['properties']['n'] == n][0]['geometry']).buffer(0) for n in ('Albania', 'North Macedonia')}; al = L['Albania']
inn = lambda g: g.intersection(SOUTH).area / g.area >= .3
s = unary_union([g for n, g in U if inn(g)]); r = unary_union([g for n, g in U if not inn(g)]).buffer(.0005).simplify(.002).buffer(-.0005)
x = unary_union([al.intersection(s.buffer(.03)).difference(r), al.difference(unary_union([s, r])).intersection(SOUTH)])
w = unary_union([x, L['North Macedonia']]); x = unary_union([x, w.buffer(.03, quad_segs=8).buffer(-.03, quad_segs=8).intersection(al), al.intersection(SOUTH).intersection(box(20.485, 41.7, 20.7, 41.9))])
x = x.buffer(.004, join_style=2).buffer(-.004, join_style=2).intersection(al); x = Polygon(max(getattr(x, 'geoms', [x]), key=A).exterior)
print('units in', sum(inn(g) for n, g in U), 'of', len(U), '| cut by the red line:', [(n, round(g.intersection(SOUTH).area / g.area, 2)) for n, g in U if .02 < g.intersection(SOUTH).area / g.area < .98])
low = al.intersection(SOUTH).difference(x); print('south of the red line but out, km2:', round(A(low), 1), '| north of it but in:', round(A(x.difference(SOUTH)), 1), '| km2', round(A(x)), 'of', round(A(al)))
json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'c': 'AL', 'km2': round(A(x)), 'pct': round(100 * A(x) / A(al), 1)}, 'geometry': mapping(x)}]}, open(os.path.join(P, 'tools/data/v540_albania.geojson'), 'w'))
