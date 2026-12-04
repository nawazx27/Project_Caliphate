"""Version 516 (Nawaz: "Draw both of the rivers and sea accurately"). The Aral Sea (Buḥayrat Khwārazm of the classical geographers) as it was in 1960,
before the Soviet irrigation took its water: one lake of about 68,000 km2 (Wikipedia), its surface about 53 m above sea level.
Its shore is rebuilt from real elevation (Mapzen terrain tiles, SRTM and others; tools/dem_fetch.py 57 42.5 62.5 47.5 7 tools/data/dem_aral_z7.npz):
all ground at or below 53.0 m joined to the middle of the old sea, its edge traced between the pixels (about 0.4 km apart), with the islands of 1960
(Kokaral, Barsa-Kelmes, Vozrozhdeniya and the rest of 2 km2 or more) left as holes. Water inside: about 68,400 km2, matching the 68,000 km2 of 1960.
This is a reconstruction from today's elevation, not a surveyed 1960 shoreline (the dry bed has since been reshaped a little by wind and salt).
Written as the entry 'aral1960' (area: true) of src/traced_rivers.json; the page draws it as a pale water sheet under today's two lakes.
Usage: python3 tools/v516_aral_1960.py tools/data/dem_aral_z7.npz   (env LEVEL, default 53.0)"""
import os, sys, json, numpy as np
from scipy.ndimage import label, gaussian_filter
from skimage import measure
from shapely.geometry import Polygon
from shapely.ops import unary_union
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LV = float(os.environ.get('LEVEL', 53.0))
geod = Geod(ellps='WGS84'); area = lambda g: abs(geod.geometry_area_perimeter(g)[0]) / 1e6
d = np.load(sys.argv[1]); h = d['h']; z = int(d['z']); x0 = int(d['x0']); y0 = int(d['y0']); ts = int(d['ts']); n = 2 ** z * ts
def px2ll(c, r):
    lon = (x0 * ts + c) / n * 360 - 180; y = np.pi * (1 - 2 * (y0 * ts + r) / n); return lon, np.degrees(np.arctan(np.sinh(y)))
hs = gaussian_filter(h, 0.7)                          # a touch of smoothing: the 1-m steps of the elevation data make no stair-steps
lab, _ = label(hs <= LV)
c = (60 + 180) / 360 * n - x0 * ts; r = (1 - np.log(np.tan(np.pi / 4 + np.radians(45) / 2)) / np.pi) / 2 * n - y0 * ts
m = lab == lab[int(r), int(c)]                        # the water joined to 60 E 45 N, the middle of the old sea
polys = []
for cc in measure.find_contours(np.pad(m, 1).astype(float), 0.5):
    if len(cc) > 3:
        lon, lat = px2ll(cc[:, 1] - 0.5, cc[:, 0] - 0.5); polys.append(Polygon(np.c_[lon, lat]).buffer(0))
polys.sort(key=lambda p: -p.area); outer = polys[0]
isl = [p for p in polys[1:] if outer.contains(p.representative_point()) and area(p) >= 2]
sea = outer.difference(unary_union(isl)) if isl else outer
sea = sea.simplify(0.002)
rings = [[[round(x, 3), round(y, 3)] for x, y in rr.coords] for p in getattr(sea, 'geoms', [sea]) for rr in [p.exterior] + list(p.interiors)]
print('level %.1f m: water %.0f km2 (outer shore %.0f km2), islands kept %d %s, rings %d, points %d' % (LV, area(sea), area(outer), len(isl),
      sorted([round(area(p)) for p in isl], reverse=True)[:6], len(rings), sum(len(q) for q in rings)))
J = os.path.join(HERE, 'src/traced_rivers.json'); out = json.load(open(J))
out['rivers'] = [x for x in out['rivers'] if x['k'] != 'aral1960'] + [{'k': 'aral1960', 'area': True,
    'n': 'Buḥayrat Khwārazm · the Aral Sea as it was in 1960 (shore rebuilt from elevation; today most of it is dry)', 'parts': rings}]
json.dump(out, open(J, 'w'), separators=(',', ':'), ensure_ascii=False)
