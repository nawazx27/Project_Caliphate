"""Version 538 (Nawaz sent the seven maps of Wikipedia's "Megali Idea": "Add what's out in v1 and v2."). Works out the land those maps claim that V1 and
V2 do not hold, and writes tools/data/v538_megali_idea.geojson (one shape per country, cut from geo2.json's own borders and coasts).
Each map is placed by a thin-plate fit of the towns it marks. Kilometres off at the towns when each is left out in turn: reference/v538_first_balkan_war_claims.png
(map 7) about 7; reference/v538_venizelos_paris_claims.jpg (map 5, a newspaper sketch) about 20. A line that rough would cut through towns, so whole
present-day units are taken (Overture Maps 2026-12-16.0, OpenStreetMap): Albania's and North Macedonia's local units and Bulgaria's municipalities with half or
more of their land inside a claim.
- Map 5's black area: Northern Epirus as far as Vlore and Berat, and Bulgaria south of the Balkan range ("Eastern Rumelia") with Pirin. The province the map
  names is taken whole (the nine provinces of ER), so the north edge is the crest of the Balkan range to Cape Emine, where map 4's Greek coast ends too.
  Across Macedonia its line is only Greece's border of 1913, used here as two fixed points.
- Map 7's grey area: southern Albania and the strip of North Macedonia with Bitola, Gevgelija and Dojran.
- Maps 1, 2, 3, 4 and 6 claim nothing beyond these two and today's Greece, Turkiye and Cyprus (checked by fitting maps 1, 2 and 4)."""
import json, os, subprocess, numpy as np, shapely, pyarrow.dataset as ds, pyarrow.fs as pafs
from scipy.interpolate import RBFInterpolator
from shapely.geometry import shape, mapping, Polygon, Point
from shapely.ops import unary_union
from pyproj import Geod
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = lambda g: abs(Geod(ellps='WGS84').geometry_area_perimeter(g)[0]) / 1e6
G = {'Nish':(21.90,43.32),'Varna':(27.91,43.21),'Berat':(19.95,40.70),'Avlona':(19.49,40.47),'Koritza':(20.78,40.62),'Kastoria':(21.27,40.52),'Xanthi':(24.89,41.14),'Saloniki':(22.94,40.64),'Larissa':(22.42,39.64),'Enos':(26.08,40.72),'Constantinople':(28.97,41.01),'Smyrna':(27.14,38.42),'Athens':(23.73,37.98),'Philippopolis':(24.75,42.14),'Ipek':(20.29,42.66),'Diakova':(20.43,42.38),'Prizrend':(20.74,42.21),'Scutari':(19.51,42.07),'Uskub':(21.43,42.00),'Kuprulu':(21.78,41.72),'Dibra':(20.52,41.52),'Durazzo':(19.45,41.32),'Okrida':(20.80,41.11),'Monastir':(21.33,41.03),'Drama':(24.15,41.15),'Orfano':(23.85,40.78),'Janina':(20.85,39.66),'Verria':(22.20,40.52),'Vodena':(22.05,40.80),'Volo':(22.94,39.36),'Sofia':(23.32,42.70),
     'Albania-Serbia-Greece':(20.98,40.86),'Serbia-Bulgaria-Greece':(22.93,41.34)}
M5 = {'Nish':(495,185),'Varna':(1065,198),'Berat':(290,504),'Avlona':(223,562),'Koritza':(365,552),'Kastoria':(403,586),'Xanthi':(793,478),'Saloniki':(557,540),'Larissa':(565,652),'Enos':(911,540),'Constantinople':(1173,471),'Smyrna':(987,830),'Athens':(633,880),'Philippopolis':(758,351),'Albania-Serbia-Greece':(362,488),'Serbia-Bulgaria-Greece':(580,408)}
M7 = {'Ipek':(333,45),'Diakova':(343,128),'Prizrend':(398,184),'Scutari':(127,226),'Uskub':(578,303),'Kuprulu':(624,392),'Dibra':(343,434),'Durazzo':(102,480),'Okrida':(396,556),'Monastir':(513,605),'Drama':(1104,597),'Orfano':(1070,713),'Janina':(369,1010),'Verria':(650,778),'Vodena':(654,690),'Volo':(832,1108),'Larissa':(722,1042),'Saloniki':(856,745),'Koritza':(367,748),'Avlona':(102,723),'Sofia':(988,124)}   # pixels of the picture enlarged 4 times
L5 = [(x + 60, y + 60) for x, y in [(163,497),(200,455),(230,434),(290,430),(302,428),(345,393),(400,365),(450,352),(490,345),(508,320),(503,290),(520,262),(560,232),(600,218),(640,213),(800,212),(930,210),(968,222),(990,235)]]   # the black area's outer edge
L7 = [(70,788),(90,788),(200,783),(240,772),(295,748),(318,715),(320,660),(335,610),(362,574),(430,585),(510,597),(600,598),(650,598),(700,585),(770,570),(830,567),(900,563),(935,572),(950,583),(1020,597),(1104,607)]   # the grey area's north edge
def merc(ll): ll = np.asarray(ll, float); return np.c_[ll[:, 0], np.degrees(np.log(np.tan(np.pi / 4 + np.radians(ll[:, 1]) / 2)))]
def inv(m): return np.c_[m[:, 0], np.degrees(2 * np.arctan(np.exp(np.radians(m[:, 1]))) - np.pi / 2)]
def fit(m, s): f = RBFInterpolator(np.array(list(m.values()), float) / 100, merc([G[k] for k in m]), kernel='thin_plate_spline', smoothing=s, degree=1); return lambda q: inv(f(np.asarray(q, float) / 100))
def dens(p, n=12): p = np.array(p, float); return np.vstack([p[i] + (p[i + 1] - p[i]) * np.linspace(0, 1, n, endpoint=False)[:, None] for i in range(len(p) - 1)] + [p[-1:]])
l5, l7 = fit(M5, 1)(dens(L5)), fit(M7, .5)(dens(L7))
A5 = Polygon([*map(tuple, l5), (28.6, l5[-1][1]), (29, 41), (29, 39), (19, 39), (18.9, l5[0][1])]).buffer(0); A7 = Polygon([*map(tuple, l7), (24.15, 39), (19, 39), (18.9, l7[0][1])]).buffer(0)
fld = lambda k: ds.field('bbox', k)
t = ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division_area/', filesystem=pafs.S3FileSystem(anonymous=True, region='us-west-2'), format='parquet').to_table(columns=['country', 'region', 'subtype', 'names', 'geometry'], filter=(fld('xmin') < 29) & (fld('xmax') > 19) & (fld('ymin') < 44.3) & (fld('ymax') > 39.5) & ds.field('country').isin(['AL', 'MK', 'BG']) & ds.field('subtype').isin(['locality', 'county'])).to_pylist()
U = [(r['country'], r['region'], dict(r['names']['common'] or []).get('en') or r['names']['primary'], r['names']['primary'], shapely.make_valid(shapely.from_wkb(r['geometry']))) for r in t if r['subtype'] == ('county' if r['country'] == 'BG' else 'locality')]
geo = json.loads(subprocess.check_output(['node', '-e', "const fs=require('fs'),t=require('./node_modules/topojson-client');const g=JSON.parse(fs.readFileSync('geo2.json'));process.stdout.write(JSON.stringify(t.feature(g,g.objects.countries)))"], cwd=P))
C = {k: shape([f for f in geo['features'] if f['properties']['n'] == n][0]['geometry']).buffer(0) for k, n in (('AL', 'Albania'), ('MK', 'North Macedonia'), ('BG', 'Bulgaria'))}
ER = {'BG-16', 'BG-13', 'BG-24', 'BG-26', 'BG-09', 'BG-21', 'BG-20', 'BG-28', 'BG-02'}
ALSO = {'BG': {'Mirkovo', 'Chelopech', 'Chavdar', 'Zlatitsa', 'Pirdop', 'Anton'},   # the Zlatitsa valley, partly in the black area: whole, so the line keeps to the crest
        'AL': {'Vlora', 'Qendër Vlorë', 'Berat'}, 'MK': set()}                       # the marked towns with the ground around them
TOWN = [Point(21.334, 41.03), Point(22.503, 41.139), Point(22.72, 41.186)]           # Bitola, Gevgelija, Dojran: on map 7's line, taken whole
fr = lambda g, a: g.intersection(a).area / g.area
def inside(c, rg, en, n, g):
    if n in ALSO[c] or en in ALSO[c]: return True
    if c == 'BG': return rg in ER or fr(g, A5) >= .5
    if c == 'AL': return max(fr(g, A5), fr(g, A7)) >= .5
    return fr(g, A7) >= .5 or any(g.covers(p) for p in TOWN)
out = []
for c in C:
    s = unary_union([u[4] for u in U if u[0] == c and inside(*u)]); r = unary_union([u[4] for u in U if u[0] == c and not inside(*u)])
    s = shapely.union_all([s], grid_size=1e-6); r = r.buffer(.0005).simplify(.003).buffer(-.0005)   # the units' borders thinned to the atlas's own detail (about 300 m), or the page would grow by 1 MB
    x = C[c].intersection(s.buffer(.03)).difference(r)
    x = unary_union([x, C[c].difference(unary_union([s, r])).intersection(A5 if c == 'BG' else unary_union([A5, A7])).intersection(s.buffer(.2))])   # lakes and coast strips that belong to no unit
    x = x.buffer(.004, join_style=2).buffer(-.004, join_style=2).intersection(C[c])
    x = unary_union([Polygon(p.exterior) for p in getattr(x, 'geoms', [x]) if p.geom_type == 'Polygon' and A(p) > .5 and p.intersection(s).area > .3 * p.area])
    out.append({'type': 'Feature', 'properties': {'c': c, 'km2': round(A(x)), 'pct': round(100 * A(x) / A(C[c]), 1)}, 'geometry': mapping(x)}); print(out[-1]['properties'], 'parts', len(getattr(x, 'geoms', [x])))
json.dump({'type': 'FeatureCollection', 'features': out}, open(os.path.join(P, 'tools/data/v538_megali_idea.geojson'), 'w'))
