"""Salween and Irrawaddy basins: label-growing priority-flood watershed on Mapzen terrain (zoom 6, ~2.3 km). Seeds: the Salween at Mae Sam Laep on the Thai border
(97.73 E 17.98 N) and the Irrawaddy at Pyay (95.22 E 18.82 N), each snapped to the lowest cell within ~8 km; sea (h <= 0) and the box edges
are 'other'. A cell takes the label of the seed whose flood reaches it first, i.e. the basin it drains to.
Usage: python3 tools/dev/salween_irrawaddy_watershed.py dem.npz out.geojson"""
import json, math, heapq, sys, numpy as np
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from rasterio import features
from rasterio.transform import Affine
d = np.load(sys.argv[1]); h = d['h'].astype(np.float32); Z = int(d['z']); x0 = int(d['x0']); y0 = int(d['y0']); TS = int(d['ts']); n = 2 ** Z
H, W = h.shape
def px(lon, lat): return ((lon + 180) / 360 * n - x0) * TS, ((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n - y0) * TS
label = np.full((H, W), -1, np.int8); heap = []
def seed(lon, lat, lab):
    x, y = px(lon, lat); x, y = int(x), int(y); r = 4
    win = h[y - r:y + r + 1, x - r:x + r + 1]; j, i = np.unravel_index(np.argmin(win), win.shape)
    yy, xx = y - r + j, x - r + i; label[yy, xx] = lab; heapq.heappush(heap, (float(h[yy, xx]), yy, xx))
seed(97.73, 17.98, 1); seed(95.22, 18.82, 2)
sea = h <= 0; label[sea] = 0
edge = np.zeros_like(sea); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
for y, x in zip(*np.nonzero((sea | edge) & (label != 1) & (label != 2))):
    label[y, x] = 0; heapq.heappush(heap, (float(h[y, x]), y, x))
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
while heap:
    z, y, x = heapq.heappop(heap); lab = label[y, x]
    for dy, dx in N8:
        yy, xx = y + dy, x + dx
        if 0 <= yy < H and 0 <= xx < W and label[yy, xx] == -1:
            label[yy, xx] = lab; heapq.heappush(heap, (max(z, float(h[yy, xx])), yy, xx))
def tolonlat(geom):
    from shapely.ops import transform
    def f(X, Y):
        X = np.asarray(X); Y = np.asarray(Y)
        return (X / TS + x0) / n * 360 - 180, np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (Y / TS + y0) / n))))
    return transform(f, geom)
out = []
for lab, name in [(1, 'Salween basin'), (2, 'Irrawaddy basin')]:
    g = unary_union([shape(s) for s, v in features.shapes((label == lab).astype(np.uint8), transform=Affine.identity()) if v == 1]).buffer(0)
    g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)   # the main body
    out.append({'type': 'Feature', 'properties': {'name': name}, 'geometry': mapping(tolonlat(g).simplify(0.005))})
json.dump({'type': 'FeatureCollection', 'features': out}, open(sys.argv[2], 'w'))
print('done')
