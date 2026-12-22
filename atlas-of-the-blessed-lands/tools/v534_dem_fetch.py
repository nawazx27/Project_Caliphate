"""Version 534: elevation mosaics for the sharp relief tiles (tools/v534_relief_tiles.py), from the open Terrain Tiles on AWS
(https://registry.opendata.aws/terrain-tiles/, 'terrarium' PNG, 256 px; data: SRTM, GMTED, ETOPO1 and others, see
https://github.com/tilezen/joerd/blob/master/docs/attribution.md), read in parallel.
Usage: python3 tools/v534_dem_fetch.py W TOP E BOTTOM zoom out_prefix   (TOP and BOTTOM in Mercator degrees, as in v534_relief_tiles.py)
Writes out_prefix.npy (int16, (metres - 4000) x 6, so to a sixth of a metre; below -450 m cut off) and out_prefix.json (tile origin)."""
import sys, io, json, math, time, urllib3, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W, TOP, E, BOT = map(float, sys.argv[1:5]); Z = int(sys.argv[5]); out = sys.argv[6]
n = 2 ** Z; T = lambda d: d / 360 * n
x0, x1 = math.floor(T(W + 180)), math.ceil(T(E + 180)) - 1
y0, y1 = max(0, math.floor(T(180 - TOP))), min(n - 1, math.ceil(T(180 - BOT)) - 1)
mos = np.lib.format.open_memmap(out + '.npy', mode='w+', dtype=np.int16, shape=((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
http = urllib3.ProxyManager(__import__('os').environ['HTTPS_PROXY'], maxsize=64, block=True, ca_certs='/root/.ccr/ca-bundle.crt') if __import__('os').environ.get('HTTPS_PROXY') else urllib3.PoolManager(maxsize=64, block=True)
bad = []
def one(a):
    x, y = a
    for i in range(6):
        try:
            r = http.request('GET', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', timeout=30, retries=False)
            if r.status == 200: break
        except Exception: pass
        time.sleep(0.5 * 2 ** i)
    else: bad.append(a); return
    p = np.asarray(Image.open(io.BytesIO(r.data)).convert('RGB')).astype(np.int32)
    mos[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.round((np.clip(p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768, -450, 8900) - 4000) * 6)
t0 = time.time(); todo = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
with ThreadPoolExecutor(64) as ex:
    for i, _ in enumerate(ex.map(one, todo)):
        if i % 1000 == 0: print(i, 'of', len(todo), round(time.time() - t0), 's', flush=True)
mos.flush(); json.dump({'z': Z, 'x0': x0, 'y0': y0, 'ts': 256}, open(out + '.json', 'w'))
print('done', out, mos.shape, 'missing', len(bad), bad[:5], round(time.time() - t0), 's')
