"""Version 533 (Nawaz: "Update to current Aral Sea"). The page shows the Aral Sea as it is today, from OpenStreetMap
(through Overture Maps release 2026-12-16.0, theme base, type water), instead of the 1960 sea of Version 516:
  - the North (Small) Aral Sea (OSM relation 8728779) and the West Aral Sea (OSM relation 5901404), with the salt lake
    Baral-Sy left in the old bed between them (OSM relation 3334885), drawn as lakes in place of Natural Earth's two Aral lakes;
  - the eastern basin's remnant, which OSM marks intermittent (way 164694940, water in some years only), drawn as a pale
    sheet with a dashed shore.
The shapes are kept in tools/data/v533_aral_osm.geojson (the tool refetches them from Overture if that file is missing).
The 1960 sea (entry aral1960 of src/traced_rivers.json) is saved to tools/data/v533_aral1960_entry.json and taken off
the page; tools/v516_aral_1960.py (or that file) puts it back. No outline changes."""
import json, os, sys
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union
import shapely
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
SRC = os.path.join(HERE, 'tools/data/v533_aral_osm.geojson')
WANT = {'r8728779': 'lake', 'r5901404': 'lake', 'r3334885': 'lake', 'w164694940': 'seasonal'}
if not os.path.exists(SRC):
    import pyarrow.fs as pfs, pyarrow.dataset as ds, pyarrow.compute as pc
    from shapely import wkb
    fs = pfs.S3FileSystem(anonymous=True, region='us-west-2'); F = lambda n: pc.field(('bbox', n))
    d = ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=water', filesystem=fs, format='parquet')
    t = d.to_table(filter=(F('xmin') < 62.0) & (F('xmax') > 57.8) & (F('ymin') < 47.0) & (F('ymax') > 43.3), columns=['names', 'sources', 'is_intermittent', 'geometry']).to_pylist()
    feats = []
    for r in t:
        rid = ((r['sources'] or [{}])[0].get('record_id') or '').split('@')[0]
        if rid in WANT: feats.append({'type': 'Feature', 'properties': {'osm': rid, 'name': (r['names'] or {}).get('primary'), 'intermittent': r['is_intermittent'], 'kind': WANT[rid]}, 'geometry': mapping(wkb.loads(r['geometry']))})
    assert len(feats) == len(WANT), [f['properties']['osm'] for f in feats]
    json.dump({'type': 'FeatureCollection', 'note': 'OpenStreetMap via Overture Maps 2026-12-16.0 (ODbL)', 'features': feats}, open(SRC, 'w'))
FC = json.load(open(SRC))['features']
def rings(kind):
    g = unary_union([shape(f['geometry']).buffer(0) for f in FC if f['properties']['kind'] == kind])
    g = shapely.set_precision(g.simplify(0.002, preserve_topology=True), 0.001)
    out = []
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'Polygon' or A(q) < 1: continue
        out.append([[[round(x, 3), round(y, 3)] for x, y in q.exterior.coords]] + [[[round(x, 3), round(y, 3)] for x, y in h.coords] for h in q.interiors if A(Polygon(h)) >= 1])
    print(kind, round(A(g)), 'km2,', len(out), 'pieces,', sum(len(r) for p in out for r in p), 'points')
    return out
lake, seas = rings('lake'), rings('seasonal')
J = os.path.join(HERE, 'src/traced_rivers.json'); T = json.load(open(J))
old = [x for x in T['rivers'] if x['k'] == 'aral1960']
if old: json.dump(old[0], open(os.path.join(HERE, 'tools/data/v533_aral1960_entry.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
T['rivers'] = [x for x in T['rivers'] if x['k'] not in ('aral1960', 'aral_now', 'aral_east')] + [
    {'k': 'aral_now', 'area': True, 'lake': True, 'replaces': ['South Aral Sea', 'North Aral Sea'], 'n': 'Aral Sea today: the North (Small) Aral and the West Aral, with the salt lake Baral-Sy between them (OpenStreetMap, 2026)', 'polys': lake},
    {'k': 'aral_east', 'area': True, 'n': 'Aral Sea, eastern basin: water in some years only (OpenStreetMap, 2026)', 'parts': [r for p in seas for r in p]}]
json.dump(T, open(J, 'w'), separators=(',', ':'), ensure_ascii=False)
