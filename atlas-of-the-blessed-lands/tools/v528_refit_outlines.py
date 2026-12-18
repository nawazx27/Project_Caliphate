"""Version 528 (Nawaz: "make the entirety of the map itself more accurate and beautiful", "make sure the borders of every country
in the map are drawn correctly", then "Yes" to the preview). The base map now has full Natural Earth 10m detail in -32..160 E, -15..64 N
(build_geo3.js FULLBOX), so the five shown outlines are refitted to it: only countries whose shape moved more than ~0.3 km are redrawn;
old land inside stays inside, old land clearly outside stays outside, and new land (finer coasts, islands, finer borders) goes to the
nearer side of the old drawing; a country wholly inside before is wholly inside now (with its islands). Parts of an outline over sea in
both maps are kept as they were. Run on Version 527 with OLD = the Version 527 geo2.json (git show 067e318:geo2.json), NEW = geo2.json,
CIN = the Version 527 src/caliph.json; writes COUT.<key> per version, then merged into src/caliph.json; run v386_areas_ellipsoid.py after.
Result: V1 +3/-2 km2, V2 +338/-96, V3 +880/-156, V4 +927/-158, V5 +33,870/-966.
refit the five shown outlines (shj, me9, grm, tib, sup) to the sharper base map.
Only countries whose shape changed between the old and the new geo2.json are redrawn; everywhere else the outline is kept exactly.
Inside a changed country: old land that was inside stays inside, old land that was clearly outside (thicker than R) stays outside,
and land that is new (finer coast, islands, finer borders) goes to whichever side of the old drawing is nearer (nearest-neighbour split).
env: OLD, NEW geo2 paths; CALIPH in/out; R (deg, default 0.004)."""
import math, json, os, sys, time
import json
def arcs(path):
    g=json.load(open(path)); sx,sy=g['transform']['scale']; tx,ty=g['transform']['translate']
    out=[]
    for a in g['arcs']:
        x=y=0; r=[]
        for dx,dy in a:
            x+=dx;y+=dy; r.append((x*sx+tx,y*sy+ty))
        out.append(r)
    return g,out

from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.validation import make_valid
def feats(path, obj='countries'):
    g,A=arcs(path)
    def arc(i):
        return A[i] if i>=0 else A[~i][::-1]
    def ring(ix):
        pts=[]
        for i in ix:
            a=arc(i); pts.extend(a if not pts else a[1:])
        return pts
    out=[]
    for geo in g['objects'][obj]['geometries']:
        t=geo.get('type'); polys=[]
        if t=='Polygon': P=[geo['arcs']]
        elif t=='MultiPolygon': P=geo['arcs']
        else: continue
        for p in P:
            rs=[ring(r) for r in p]
            if len(rs[0])<4: continue
            polys.append(Polygon(rs[0],[r for r in rs[1:] if len(r)>=4]))
        out.append((geo.get('id'),(geo.get('properties') or {}).get('n'),make_valid(MultiPolygon(polys)) if polys else None))
    return out
def outline(polys):
    ps=[]
    for p in polys:
        if len(p[0])<4: continue
        ps.append(make_valid(Polygon(p[0],[r for r in p[1:] if len(r)>=4])))
    return unary_union(ps)

import json, os, sys, time, shapely, numpy as np
from shapely.geometry import Polygon, MultiPoint
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from pyproj import Geod
G = Geod(ellps='WGS84'); A = lambda g: 0 if g.is_empty else abs(G.geometry_area_perimeter(g)[0]) / 1e6
OLD, NEW, CIN, COUT = os.environ['OLD'], os.environ['NEW'], os.environ['CIN'], os.environ['COUT']; R = float(os.environ.get('R', '0.004'))
KEYS = os.environ.get('KEYS', 'shj,me9,grm,tib,sup').split(',')
C = json.load(open(CIN))
_PG = lambda g: unary_union([p for p in shapely.get_parts(shapely.make_valid(g)) if p.geom_type in ('Polygon', 'MultiPolygon') and p.area > 0])
fo = {(i, n): _PG(g) for i, n, g in feats(OLD) if g is not None}; fn = {(i, n): _PG(g) for i, n, g in feats(NEW) if g is not None}
from shapely.geometry import GeometryCollection
for k in set(fo) ^ set(fn): print('only in one:', k, k in fo, k in fn); fo.setdefault(k, Polygon()); fn.setdefault(k, Polygon())
import math
HA = None   # filled below, once both maps are read
HA = {k: (shapely.hausdorff_distance(fo[k].boundary, fn[k].boundary) if not fo[k].is_empty else None) for k in fn}
changed = [k for k in fo if (lambda h: h is None or math.isnan(h) or h > 0.003)(HA.get(k))]   # moved more than ~0.3 km somewhere
print('countries', len(fo), 'changed', len(changed))
def poly_in(polys):
    return unary_union([Polygon(p[0], [r for r in p[1:] if len(r) >= 4]).buffer(0) for p in polys if len(p[0]) >= 4])
def poly_out(X):
    X = shapely.set_precision(X.buffer(0), 0.001); o = []
    for q in getattr(X, 'geoms', [X]):
        if q.geom_type != 'Polygon' or A(q) < 0.005: continue
        q = orient(Polygon(q.exterior, [h for h in q.interiors if A(Polygon(h)) >= 100]), 1.0)
        o.append([[[round(u_, 3), round(v_, 3)] for u_, v_ in rr.coords] for rr in [q.exterior, *q.interiors]])
    return o
def bnd(geom):
    geom = unary_union([p for p in shapely.get_parts(geom) if p.geom_type in ('Polygon', 'MultiPolygon')])
    if geom.is_empty: return None
    b = shapely.boundary(geom); shapely.prepare(b); return b
def samples(b, clip, step=0.002):
    b = shapely.intersection(b, clip) if b is not None and shapely.intersects(b, clip) else None
    if b is None or b.is_empty: return np.zeros((0, 2))
    pts = []
    for ln in shapely.get_parts(b):
        if ln.is_empty or ln.length == 0: continue
        n = max(2, int(ln.length / step) + 1)
        pts.append(shapely.get_coordinates(shapely.line_interpolate_point(ln, np.linspace(0, ln.length, n))))
    return np.vstack(pts) if pts else np.zeros((0, 2))
def split(g, IN, OUT, BI, BO):
    """the part of g nearer to IN than to OUT"""
    dI, dO = g.distance(IN), g.distance(OUT)
    if min(dI, dO) > 0.03: return g if dI < dO else None   # an island well off both: to the nearer side, whole
    if dO == 0 and dI == 0 or abs(dI - dO) < (lambda b: max(b[2] - b[0], b[3] - b[1]))(g.bounds) + 0.01:
        clip = g.envelope.buffer(min(max(dI, dO), 0.05) + 0.05)
        pi, po = samples(BI, clip), samples(BO, clip)
        if len(pi) == 0: return None
        if len(po) == 0: return g
        P = np.vstack([pi, po]); lab = np.r_[np.ones(len(pi), bool), np.zeros(len(po), bool)]
        P, ix = np.unique(np.round(P, 7), axis=0, return_index=True); lab = lab[ix]
        cells = shapely.get_parts(shapely.voronoi_polygons(MultiPoint(P), extend_to=clip.buffer(1), ordered=True))
        inside = unary_union([c for c, l in zip(cells, lab) if l])
        return shapely.intersection(g, inside)
    return g if dI < dO else None
for key in KEYS:
    t = time.time(); O = poly_in(C[key]['polys']); shapely.prepare(O)
    NEAR = {k for k in changed if shapely.dwithin(fo[k], O, 0.3) or shapely.dwithin(fn[k], O, 0.3)}; near = lambda k: k in NEAR
    print(key, 'near changed', len(NEAR), '%.0fs' % (time.time() - t), flush=True)
    U = unary_union([fo[k].union(fn[k]) for k in changed if near(k)])
    parts = []
    for k in changed:
        Co, Cn = fo[k], fn[k]
        if not near(k): continue
        inO = Co.intersection(O)
        if inO.is_empty and Cn.intersection(O).is_empty:
            # nothing of it was inside: only new land touching the outline could come in
            continue
        from shapely.geometry import box as _box
        b_ = inO.bounds if not inO.is_empty else Cn.intersection(O).bounds; BOX = _box(b_[0] - 1, b_[1] - 1, b_[2] + 1, b_[3] + 1)
        outO = Co.intersection(BOX).difference(O); OUTSEED = outO.buffer(-R).buffer(R).intersection(outO) if not outO.is_empty else outO
        thin = outO.difference(OUTSEED) if not outO.is_empty else outO
        thin = unary_union([p for p in shapely.get_parts(thin) if p.area > 0 and p.intersects(inO)]) if not thin.is_empty and not inO.is_empty else Polygon()
        INSEED = Co.intersection(BOX).intersection(O).union(thin)   # inside, plus only those thin outside slivers that touch the inside
        PG = lambda g: unary_union([p for p in shapely.get_parts(g) if p.geom_type in ('Polygon', 'MultiPolygon') and p.area > 0]) if not g.is_empty else g
        INSEED = PG(INSEED); OUTSEED = PG(Co.intersection(BOX).difference(INSEED))
        print('  ', k, 'seeds %.0fs' % (time.time() - t), flush=True)
        if Co.area - inO.area < 1e-6:   # the whole old country was inside: the whole new one is
            parts.append(Cn); continue
        if OUTSEED.is_empty: OUTSEED = Co.difference(O).buffer(-R).buffer(R)   # its outside part lies beyond the box: use all of it
        keep = [Cn.intersection(INSEED), Cn.intersection(O)]
        gain = Cn.intersection(BOX).difference(Co).difference(O); shapely.prepare(INSEED); shapely.prepare(OUTSEED); BI, BO = bnd(INSEED), bnd(OUTSEED)
        print('  ', k, len(shapely.get_parts(gain)), 'pieces', flush=True)
        for g in shapely.get_parts(gain):
            if g.is_empty or g.area == 0: continue
            s = split(g, INSEED, OUTSEED, BI, BO)
            if s is not None and not s.is_empty: keep.append(s)
        parts.append(unary_union(keep))
    newO = O.difference(U).union(unary_union(parts))
    # the outline's own parts over sea in both maps are kept (O minus U keeps them; inside U only land is redrawn)
    o = poly_out(newO)
    X = poly_in(o)
    print(key, 'old km2 %.0f new km2 %.0f' % (A(O), A(X)), 'added %.0f removed %.0f' % (A(X.difference(O)), A(O.difference(X))),
          'pts', sum(len(r) for p in C[key]['polys'] for r in p), '->', sum(len(r) for p in o for r in p), '%.0fs' % (time.time() - t))
    C[key]['polys'] = o
    json.dump({key: o}, open(COUT + '.' + key, 'w'), separators=(',', ':'))
