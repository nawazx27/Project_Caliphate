"""Version 515 (preview): a sharper relief for the heartlands and a gentle sea depth.
Nawaz: "Make the map itself more beautiful".

1. relief_heart.webp: shaded relief of real elevation (Mapzen terrain tiles, SRTM/GMTED/ETOPO1; tools/dem_fetch.py at zoom 6)
   for 22-64 E, 8-44 N, at PXD pixels per degree (the old relief_full.webp has 20), as sepia shade and warm light with transparency
   (normal blend: the old picture's overlay blend can hardly darken pale parchment). Its edges fade out (no seam). The page shows
   it only when zoomed in, where the old picture is enlarged into soft blobs.
2. relief_full.webp: its sea (neutral grey before) now carries the depth of the water (zoom-4 tiles, ETOPO1): shallow shelves a
   little lighter (the Gulf, the Red Sea's edges, the Sunda shelf), the deep ocean unchanged. Land is untouched. Made from tools/relief/relief_full_pre515.webp, the picture as
   it was before this version, so the script can be rerun.
Usage: python3 tools/v515_relief_detail.py dem_heart_z6.npz dem_sheet_z4.npz   (env PXD, default 40)"""
import sys, os, math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, binary_erosion, distance_transform_edt

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PXD = float(os.environ.get('PXD', 40))
merc = lambda lat: np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))

def load(fn):
    d = np.load(fn); return d['h'].astype(np.float32), int(d['z']), int(d['x0']), int(d['y0']), int(d['ts'])

def sample(h, z, x0, y0, ts, lon, lat, order=1):
    """elevation at lon/lat grids from a Web-Mercator mosaic"""
    n = 2 ** z * ts
    X = (lon + 180) / 360 * n - x0 * ts - 0.5
    Y = (1 - merc(lat) / np.pi) / 2 * n - y0 * ts - 0.5
    return map_coordinates(h, [Y, X], order=order, mode='nearest')

def grid(W, S, E, N, pxd):
    ox = int(round((E - W) * pxd)); oy = int(round(ox * (merc(N) - merc(S)) / np.radians(E - W)))
    ys = merc(N) - (np.arange(oy) + 0.5) / oy * (merc(N) - merc(S))
    lat = np.degrees(2 * np.arctan(np.exp(ys)) - np.pi / 2)
    lon = W + (np.arange(ox) + 0.5) / ox * (E - W)
    LA, LO = np.meshgrid(lat, lon, indexing='ij'); return LO, LA

def hillshade(h, lat, pxd):
    """multi-directional hillshade (NW key light, W and N fill), slopes in metres per metre"""
    py = 111320.0 / pxd * np.cos(np.radians(lat))   # a Mercator pixel is square on the ground: cos(lat) of a degree, both ways
    gy, gx = np.gradient(h)
    gx = gx / py; gy = -gy / py                        # rows run south, so flip y
    slope = np.arctan(np.hypot(gx, gy) * 2.2)          # 2.2x height exaggeration for a small-scale map
    aspect = np.arctan2(gy, -gx)
    out = 0
    for az, wt in ((315, .6), (270, .2), (0, .2)):
        a = np.radians(360 - az + 90); alt = np.radians(42)
        out = out + wt * (np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(a - aspect))
    flat = np.sin(np.radians(42))
    return out - flat                                   # 0 on flat ground

def feather(shape, w):
    """1 inside, falling smoothly to 0 over w pixels at the picture's edges"""
    yy = np.minimum(np.arange(shape[0]), np.arange(shape[0])[::-1])[:, None]
    xx = np.minimum(np.arange(shape[1]), np.arange(shape[1])[::-1])[None, :]
    f = np.clip(np.minimum(yy, xx) / w, 0, 1); return f * f * (3 - 2 * f)

# ---- 1. the heartland detail relief ----
W, S, E, N = 22, 8, 64, 44
h, z, x0, y0, ts = load(sys.argv[1])
LO, LA = grid(W, S, E, N, PXD * 2)                      # work at twice the output size, then shrink: crisper ridges, no stair-steps
hh = sample(h, z, x0, y0, ts, LO, LA)
land = hh > 0
hs = hillshade(np.maximum(hh, 0), LA, PXD * 2)          # sea floor flattened to 0: the coast gets no false cliff
hs[~land] = 0
hs = np.asarray(Image.fromarray(hs.astype(np.float32), mode='F').resize((LO.shape[1] // 2, LO.shape[0] // 2), Image.BOX))
lm = np.asarray(Image.fromarray(land.astype(np.float32), mode='F').resize((LO.shape[1] // 2, LO.shape[0] // 2), Image.BOX)) > 0.5
# the light and shade of the land, without the broad regional tilt (a blur of about 0.6 degree taken away), over land only
nb = lambda x, s: gaussian_filter(x * lm, s) / (gaussian_filter(lm.astype(np.float32), s) + 1e-4)
det = (hs - nb(hs, 0.6 * PXD)) * lm
s = np.std(det[lm]); v = np.tanh(det / (1.7 * s))          # -1 deepest shade ... +1 brightest light
# drawn as sepia shade with transparency, normal blend (the old picture's overlay blend can darken pale parchment by only a few
# percent); one colour for the whole picture keeps the file small; nothing over the sea or on the coastline pixels
coast = np.clip(distance_transform_edt(lm) - 0.5, 0, 1.5) / 1.5
alpha = np.clip(-v, 0, 1) ** float(os.environ.get('GAM', 1.35)) * float(os.environ.get('SH', .60)) * feather(v.shape, 2.5 * PXD) * coast   # a power above 1 keeps flat ground clean, real slopes strong
rgba = np.zeros(v.shape + (4,), np.uint8); rgba[..., 0], rgba[..., 1], rgba[..., 2] = 64, 47, 30
alpha = gaussian_filter(alpha, 0.6)                       # a touch of softening: no stair-steps when the picture is enlarged
rgba[..., 3] = np.clip(alpha * 255, 0, 255).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save(os.path.join(P, 'relief_heart.webp'), quality=int(os.environ.get('Q', 70)), alpha_quality=int(os.environ.get('AQ', 60)), method=6)
print('relief_heart.webp', v.shape[::-1], os.path.getsize(os.path.join(P, 'relief_heart.webp')), 'bytes')

# ---- 2. sea depth in the old sheet ----
pre = os.path.join(P, 'tools/relief/relief_full_pre515.webp')
if not os.path.exists(pre):
    Image.open(os.path.join(P, 'relief_full.webp')).save(pre, lossless=True)
old = np.asarray(Image.open(pre).convert('L')).astype(np.float32)
LO2, LA2 = grid(-30, -36.5, 104, 60, old.shape[1] / 134)
LO2, LA2 = LO2[:old.shape[0]], LA2[:old.shape[0]]
h4, z4, x04, y04, ts4 = load(sys.argv[2])
d = sample(h4, z4, x04, y04, ts4, LO2, LA2)
sea = (np.abs(old - 128) < 1.5) & (d < 0)               # the old picture's sea is flat neutral grey
sea = binary_erosion(sea, iterations=1)                  # leave the coastline pixels alone
dep = gaussian_filter(np.clip(-d, 0, 6000), 3.0)
t = np.clip(np.log1p(dep / 60) / np.log1p(5000 / 60), 0, 1)   # 0 on the shore, 1 at 5,000 m
val = 20 * (1 - t) ** 1.5                                 # lighter over shallow shelves, neutral over the deep ocean (so the picture's edge in the open sea leaves no seam)
fade = np.clip(distance_transform_edt(sea) / 3, 0, 1)    # ease in over 3 px from the coast
val = val * fade * feather(old.shape, 90)
new = old.copy(); new[sea] = 128 + val[sea]
Image.fromarray(np.clip(new, 0, 255).astype(np.uint8)).save(os.path.join(P, 'relief_full.webp'), quality=66, method=6)
print('relief_full.webp', os.path.getsize(os.path.join(P, 'relief_full.webp')), 'bytes; sea pixels changed', int(sea.sum()))
