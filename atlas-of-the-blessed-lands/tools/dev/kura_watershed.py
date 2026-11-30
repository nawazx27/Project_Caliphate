"""Kura basin above the Mingachevir dam (Georgia's Kura with the Aragvi, Ksani, Liakhvi, Alazani and Iori): label-growing priority flood on
Mapzen terrain (zoom 7, ~1 km). Seed: the Kura at the Mingachevir dam (47.03 E 40.79 N); sea (h <= 0) and the box edges are 'other'.
Usage: python3 tools/dev/kura_watershed.py dem.npz out.geojson kura_lines.json"""
import json, math, heapq, sys, numpy as np
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
import shapely
from rasterio import features
from rasterio.transform import Affine
d = np.load(sys.argv[1]); h = d['h'].astype(np.float32); Z = int(d['z']); x0 = int(d['x0']); y0 = int(d['y0']); TS = int(d['ts']); n = 2 ** Z
H, W = h.shape
def px(lon, lat): return ((lon + 180) / 360 * n - x0) * TS, ((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n - y0) * TS
label = np.full((H, W), -1, np.int8); heap = []
# seeds: the Kura line above the dam (base map, burned in) and the Mingachevir reservoir (a 12 km disk), so the lowland below the dam
# cannot flood back into the basin through the dam gap
kura = json.load(open(sys.argv[3]))
for ln in kura:
    for (a, b), (c2, d2) in zip(ln[:-1], ln[1:]):
        if max(a, c2) > 47.0: continue
        for t in np.linspace(0, 1, 40):
            x, y = px(a + t * (c2 - a), b + t * (d2 - b)); x, y = int(x), int(y)
            if 0 <= y < H and 0 <= x < W and label[y, x] == -1: label[y, x] = 1; heapq.heappush(heap, (float(h[y, x]), y, x))
cx, cy = px(46.85, 40.88); R = int(12 / (40075 * math.cos(math.radians(40.9)) / (n * TS)))
for y in range(int(cy) - R, int(cy) + R + 1):
    for x in range(int(cx) - R, int(cx) + R + 1):
        if (x - cx) ** 2 + (y - cy) ** 2 <= R * R and 0 <= y < H and 0 <= x < W and label[y, x] == -1:
            label[y, x] = 1; heapq.heappush(heap, (float(h[y, x]), y, x))
sea = h <= 0; edge = np.zeros_like(sea); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
for y, x in zip(*np.nonzero((sea | edge) & (label != 1))): label[y, x] = 0; heapq.heappush(heap, (float(h[y, x]), y, x))
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
while heap:
    z, y, x = heapq.heappop(heap); lab = label[y, x]
    for dy, dx in N8:
        yy, xx = y + dy, x + dx
        if 0 <= yy < H and 0 <= xx < W and label[yy, xx] == -1:
            label[yy, xx] = lab; heapq.heappush(heap, (max(z, float(h[yy, xx])), yy, xx))
g = unary_union([shape(s) for s, v in features.shapes((label == 1).astype(np.uint8), transform=Affine.identity()) if v == 1]).buffer(0)
g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
def f(c):
    X, Y = c[:, 0], c[:, 1]
    return np.c_[(X / TS + x0) / n * 360 - 180, np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (Y / TS + y0) / n))))]
g = shapely.transform(g, f).simplify(0.003)
json.dump({'type': 'Feature', 'properties': {'name': 'Kura basin above Mingachevir'}, 'geometry': mapping(g)}, open(sys.argv[2], 'w'))
print('done')
