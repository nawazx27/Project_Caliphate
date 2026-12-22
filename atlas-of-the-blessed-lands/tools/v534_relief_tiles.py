"""Version 534: the sharp relief of the whole map, as small pictures ("tiles") the page loads only where and when you zoom in.
Real elevation (tools/v534_dem_fetch.py), shaded like a printed atlas: sepia shade on the slopes away from the light, a little warm
light on the slopes facing it, nothing on flat ground, nothing over the sea.

Five levels, each twice as sharp as the one before (pixels per degree of longitude):
  -1 (folder m1): 20, the whole sheet in eight pictures, for the opening views
  0: 40    the whole sheet, 20 W - 159 E, 12 S - 67 N   1: 80   the same sheet
  2: 160   18.4 - 56.8 E, 13.3 - 45.9 N (al-Sham, al-Hijaz, Egypt, Iraq, Anatolia, Yemen)   3: 320   31.2 - 44 E, 19.4 - 36 N (al-Sham and al-Hijaz)
A tile is 1024 x 1024 px; tile (level, x, y) covers 25.6 / 2**level "Mercator degrees" (a degree of longitude) on each side, counted from
20 W and from Mercator 90.2 down, so four tiles of a level cover one tile of the level above exactly. Tiles without land are not written.
Writes relief/<level>/<x>_<y>.webp and src/relief_tiles.json (which tiles exist).
Usage: python3 tools/v534_relief_tiles.py <dem folder with z8, z9, z10> [levels, e.g. -1,0,1,2,3]"""
import sys, os, json, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter1d, maximum_filter1d
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DEM = sys.argv[1]; LEVELS = [int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '-1,0,1,2,3').split(',')]
OUT = os.environ.get('OUT', os.path.join(HERE, 'relief'))
X0, Y0, TS, PX = -20.0, 90.2, 25.6, 1024
NX, NY = 7, 4
SRC = {-1: 'z8', 0: 'z8', 1: 'z8', 2: 'z9', 3: 'z10'}
REF2 = {(x, y) for x in (3, 4, 5) for y in (3, 4, 5)}                 # level-1 tiles drawn at level 2 too (in whole, so the levels join)
REF3 = {(x, y) for x in (8, 9) for y in (8, 9, 10)}                   # level-2 tiles drawn at level 3 too
# strength per level: how much the heights are exaggerated (finer pictures show steeper real slopes, so they need less)
EXAG = {-1: 6.6, 0: 5.4, 1: 4.4, 2: 3.4, 3: 2.7}
SH, GAM, LI = float(os.environ.get('SH', .62)), float(os.environ.get('GAM', 1.25)), float(os.environ.get('LI', .34))
Q, AQ = int(os.environ.get('Q', 5)), int(os.environ.get('AQ', 30))
def want(l):
    if l < 0: return [(x, y) for y in range(2) for x in range(4)]
    if l < 2: return [(x, y) for y in range(NY * 2 ** l) for x in range(NX * 2 ** l)]
    ref = REF2 if l == 2 else REF3
    return sorted((2 * x + i, 2 * y + j) for x, y in ref for i in (0, 1) for j in (0, 1))
def shade(h, lat, pxd):
    p = 111320.0 / pxd * np.cos(np.radians(lat))[:, None]
    gy, gx = np.gradient(h); return gx / p, -gy / p
def lit(gx, gy, ex):
    sl = np.arctan(np.hypot(gx, gy) * ex); asp = np.arctan2(gy, -gx); out = 0
    for az, wt in ((315, .62), (270, .19), (0, .19)):
        a = np.radians(360 - az + 90); alt = np.radians(42)
        out = out + wt * (np.sin(alt) * np.cos(sl) + np.cos(alt) * np.sin(sl) * np.cos(a - asp))
    return (out - math.sin(math.radians(42))).astype(np.float32)
def unline(h):
    """the source has a few dead-straight seams (some rows or columns, up to hundreds of metres off, e.g. at 29.1 N, 36-37 E): where a run of
    200 points in one row stands off from the ground 10 rows either side the same way, those rows are bridged; no real ridge is that straight"""
    for ax in (0, 1):
        g = h if ax == 0 else h.T; n = g.shape[0]
        if n < 40: continue
        up, dn = g[np.maximum(np.arange(n) - 10, 0)], g[np.minimum(np.arange(n) + 10, n - 1)]; e = g - (up + dn) / 2; bad = np.zeros(g.shape, bool)
        for sg in (1, -1):
            f = ((sg * e > 45) & (np.abs(up - dn) < .6 * np.abs(e))).astype(np.float32)
            run = uniform_filter1d(f, 201, axis=1) > .9
            if run.any(): bad |= maximum_filter1d(run.astype(np.uint8), 801, axis=1) > 0
        if not bad.any(): continue
        bad = maximum_filter1d(bad.astype(np.uint8), 13, axis=0) > 0; g = g.copy()
        for c in np.nonzero(bad.any(0))[0]:
            r = np.nonzero(bad[:, c])[0]; ok = np.nonzero(~bad[:, c])[0]; g[r, c] = np.interp(r, ok, g[ok, c])
        h = g if ax == 0 else g.T
    return h
LAND = None
def landmask(lon0, my0, n, step):
    """the page's own land (Natural Earth 10m), so the shade stops exactly at the drawn coast, and land below the level of the sea (the
    Jordan valley, the Caspian lowland, Qattara) is land"""
    global LAND
    if LAND is None:
        LAND = []
        for f in json.load(open(os.path.join(HERE, 'ne_10m_admin_0_countries.geojson')))['features']:
            g = f['geometry']
            for pl in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
                rs = [np.array(r, float) for r in pl]
                rs = [np.c_[r[:, 0], np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(r[:, 1], -84, 84)) / 2)))] for r in rs]
                LAND.append((rs[0].min(0), rs[0].max(0), rs))
    im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); w = n * step
    for lo, hi, rs in LAND:
        if hi[0] < lon0 or lo[0] > lon0 + w or hi[1] < my0 - w or lo[1] > my0: continue
        r = rs[0]; d.polygon([tuple(v) for v in np.c_[(r[:, 0] - lon0) / step - .5, (my0 - r[:, 1]) / step - .5]], fill=1)   # holes are other countries (enclaves), so land too
    return np.asarray(im, np.float32)
def tile(a):
    l, x, y = a; pxd = 40 * 2 ** l; size = TS / 2 ** l; m = json.load(open(f'{DEM}/{SRC[l]}.json'))
    mos = np.load(f'{DEM}/{SRC[l]}.npy', mmap_mode='r'); nz = 2 ** m['z'] * 256; ss = 2; pad = 48 * ss   # worked at twice the size, then shrunk: crisp ridges, no stair-steps
    n = PX * ss + 2 * pad; d = 1 / (pxd * ss)
    lon = X0 + x * size + (np.arange(n) - pad + .5) * d; my = Y0 - y * size - (np.arange(n) - pad + .5) * d
    cx = (lon + 180) / 360 * nz - m['x0'] * 256 - .5; cy = (180 - my) / 360 * nz - m['y0'] * 256 - .5
    if l >= 0 and (cx[pad] < -2 or cx[-pad] > mos.shape[1] + 2): return None
    a0, a1, b0, b1 = int(max(0, cy[0] - 8)), int(min(mos.shape[0], cy[-1] + 9)), int(max(0, cx[0] - 8)), int(min(mos.shape[1], cx[-1] + 9))
    if a1 - a0 < 8: return None
    h = np.asarray(mos[a0:a1, b0:b1]).astype(np.float32) / 6 + 4000
    h = unline(h)
    f = nz / 360 / (pxd * ss)                                             # elevation points per working pixel
    LM = landmask(lon[0] - d / 2, my[0] + d / 2, n, d)
    if (LM[pad:-pad, pad:-pad] > .5).mean() < 1e-4: return None
    # the sea is flattened to its surface (0, the Caspian -28), so its depths cast no shade on the coast; land below the sea's level keeps its height
    hl = (180 - (np.arange(a0, a1) + .5 + m['y0'] * 256) / nz * 360); hl = np.degrees(2 * np.arctan(np.exp(np.radians(hl))) - np.pi / 2)[:, None]
    ho = ((np.arange(b0, b1) + .5 + m['x0'] * 256) / nz * 360 - 180)[None, :]; low = np.zeros(h.shape, bool)
    for w_, s_, e_, n_ in ((34.9, 30.2, 36, 33.3), (26, 28.4, 31.2, 30.9), (24.5, 28.6, 26.5, 29.8), (88, 42, 91, 43.4), (39.5, 11.3, 42.7, 14.9), (5.2, 33.2, 9, 35), (56, 39, 59.2, 43.2)): low |= (ho > w_) & (ho < e_) & (hl > s_) & (hl < n_)
    cas = (ho > 44) & (ho < 56) & (hl > 36) & (hl < 50); h = np.where(low, h, np.where(cas, np.maximum(h, -28), np.maximum(h, 0)))
    h = gaussian_filter(h, max(0.45, (1.0 if l <= 0 else .5) * f))
    YY, XX = np.meshgrid(cy - a0, cx - b0, indexing='ij')
    H = map_coordinates(h, [YY, XX], order=1 if f > .9 else 3, mode='nearest')
    lat = np.degrees(2 * np.arctan(np.exp(np.radians(my))) - np.pi / 2)
    v = lit(*shade(H, lat, pxd * ss), EXAG[l])
    # the great ranges as a whole too (a printed map's shading reads at arm's length): a softer shade of the smoothed ground added in
    Hs = gaussian_filter(H, 7 * ss); v = .8 * v + .45 * lit(*shade(Hs, lat, pxd * ss), EXAG[l] * 1.5)
    v = v[pad:-pad, pad:-pad].reshape(PX, ss, PX, ss).mean((1, 3)); lm = LM[pad:-pad, pad:-pad].reshape(PX, ss, PX, ss).mean((1, 3))
    t = np.tanh(v / .27); coast = np.clip((lm - .5) * 2, 0, 1)
    dark = np.clip(-t, 0, 1) ** GAM * SH * coast; light = np.clip(t, 0, 1) ** 1.3 * LI * coast
    al = np.maximum(dark, light); w = np.clip(light / (dark + light + 1e-6), 0, 1); w = gaussian_filter(w.astype(np.float32), 1.2)
    mm = Y0 - y * size - (np.arange(PX) + .5) * size / PX; al = al * (np.clip((Y0 - mm) / 2.5, 0, 1) * np.clip((mm + 12.2) / 2.5, 0, 1))[:, None]
    if l < 0: al = al * np.clip((159.2 - (X0 + x * size + (np.arange(PX) + .5) * size / PX)) / 2.5, 0, 1)[None, :]         # fades out at the top and bottom of the sheet, so it meets the page's own relief without a hard line
    rgb = np.array([62, 45, 28.]) * (1 - w[..., None]) + np.array([255, 250, 232.]) * w[..., None]
    im = np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8)
    p = f'{OUT}/{"m1" if l < 0 else l}/{x}_{y}.webp'; os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(im, 'RGBA').save(p, quality=Q, alpha_quality=AQ, method=6)
    return (l, x, y, os.path.getsize(p))
if __name__ == '__main__':
    only = os.environ.get('ONLY'); jobs = [(l, x, y) for l in LEVELS for x, y in want(l)]
    if only: jobs = [tuple(map(int, s.split('/'))) for s in only.split(',')]
    with ProcessPoolExecutor(int(os.environ.get('NP', 4))) as ex: res = [r for r in ex.map(tile, jobs) if r]
    for l in LEVELS: r = [q[3] for q in res if q[0] == l]; print('level', l, len(r), 'tiles', round(sum(r) / 1e6, 2), 'MB', 'largest', max(r or [0]))
    if not only:
        have = {l: sorted([q[1], q[2]] for q in res if q[0] == l) for l in LEVELS}
        J = os.path.join(HERE, 'src/relief_tiles.json'); old = json.load(open(J))['have'] if os.path.exists(J) else {}; have = {**old, **{str(l): v for l, v in have.items()}}   # levels not drawn this time keep their list
        json.dump({'x0': X0, 'y0': Y0, 'size': TS, 'have': have, 'ref': {2: sorted(REF2), 3: sorted(REF3)}}, open(os.path.join(HERE, 'src/relief_tiles.json'), 'w'), separators=(',', ':'))
