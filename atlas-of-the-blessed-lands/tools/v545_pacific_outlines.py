"""Version 545: the same for V5's outline (CALIPH.sup) and the extra islands (extraLand) in src/caliph.json: rings west of 169.3 W go 360 degrees further east, and
the pieces of Fiji's islands that 180 degrees had cut are joined. Every other ring stays as it was. Run once."""
import json, os
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/caliph.json'); C = json.load(open(F))
for k in ('sup', 'extraLand'):
    P = C[k]['polys']; w = [i for i, r in enumerate(P) if max(p[0] for p in r[0]) < -169.3]; e = [i for i, r in enumerate(P) if max(p[0] for p in r[0]) >= 179.999]
    mv = [[[[round(x + 360, 3), y] for x, y in q] for q in P[i]] for i in w]; seam = [r for r in mv if min(p[0] for p in r[0]) <= 180.001]; far = [r for r in mv if r not in seam]
    g = unary_union([Polygon(r[0], r[1:]).buffer(.004, join_style=2) for r in seam + [P[i] for i in e]]).buffer(-.004, join_style=2) if seam else None
    out = [] if g is None else [[[[round(x, 3), round(y, 3)] for x, y in q.coords] for q in [orient(p).exterior, *orient(p).interiors]] for p in getattr(g, 'geoms', [g]) if p.area > 1e-7]
    print(k, 'moved', len(w), '| at the seam', len(seam), '+', len(e), '->', len(out), [Polygon(r[0]).bounds for r in out], 'valid', all(Polygon(r[0], r[1:]).is_valid for r in out))
    drop = set(w) | (set(e) if seam else set()); C[k]['polys'] = [r for i, r in enumerate(P) if i not in drop] + out + far
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
