"""Version 534: the map's rivers and lakes, whole and up to date, in one file (src/water.json).

Rivers
  - Natural Earth 10m rivers, every one of them (ranks 1-9) that reaches the lands the five versions touch (20 W - 160 E, 13 S - 64 N), at full
    detail; before, only a chosen list was drawn, many cut off part way (the Brahmaputra had no Tibetan course, the Irrawaddy, Godavari,
    Mahanadi, Atbara, Awash, Ili were missing). The rest of the world keeps the great rivers (ranks 1-4).
  - Where a river has its own end-to-end tracing (the four rivers, the Aras, the Amu and Syr Darya) Natural Earth's coarser copy is left out.
  - Rivers of al-Sham, Iraq and western Iran that Natural Earth lacks or draws coarsely, from OpenStreetMap (Overture Maps 2026-12-16.0):
    the Tigris end to end, the Orontes, Litani, Khabur, Balikh, the two Zabs, Adhaim, Diyala, Karun, Dez, Yarmuk, Barada, Quwayq, Zarqa, Zayanda.
Lakes
  - Today's lakes and reservoirs from OpenStreetMap (same release): 15 km2 and up from Egypt to Iran and the Horn, 60 km2 and up in the rest of the lands of V5, 300 km2 and up around them,
    in place of Natural Earth's older shores. New on the map: the Grand Ethiopian Renaissance Dam lake, the Toshka lakes, the Merowe reservoir.
    Lakes OpenStreetMap marks intermittent (salt lakes, chotts, hamuns) from 200 km2 are drawn as pale sheets with a dashed shore.
  - Natural Earth's lakes stay where OpenStreetMap gave none, and in the rest of the world.
Usage: python3 tools/v534_rivers_lakes.py <folder with ne/ (Natural Earth) and ovd/ (Overture pickles, tools/v534_overture_water.py)> [rivers|lakes|join]   (rivers and lakes can run side by side, then join)"""
import sys, os, json, glob, math, pickle, collections
import shapely
from shapely import wkb
from shapely.geometry import shape, box, LineString, MultiLineString, Polygon
from shapely.ops import unary_union, linemerge
from shapely.strtree import STRtree
from pyproj import Geod
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); IN = sys.argv[1]
G = Geod(ellps='WGS84'); AREA = lambda g: abs(G.geometry_area_perimeter(g)[0]) / 1e6; KM = lambda g: G.geometry_length(g) / 1000
BOX = box(-20, -13, 160, 64); HEART = box(26, 8, 62, 43)
r3 = lambda cs: [[round(x, 3), round(y, 3)] for x, y in cs]
def dedup(r): return [p for i, p in enumerate(r) if i == 0 or p != r[i - 1]]
lines = lambda g: [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and len(l.coords) > 1]
name = lambda r: (r['names'] or {}).get('primary') or ''
PART = sys.argv[2] if len(sys.argv) > 2 else 'both'; TMP = lambda k: f'{IN}/v534_{k}.json'
def rivers():
    # ---------------- rivers ----------------
    four = json.load(open(f'{HERE}/src/four_rivers.json'))['rivers']; tr = [r for r in json.load(open(f'{HERE}/src/traced_rivers.json'))['rivers'] if not r.get('area') and not r.get('osm534')]
    have = [LineString(p) for r in four + tr for p in r['parts'] if len(p) > 1]
    # OpenStreetMap rivers for the heartland
    OSM = [   # key, name on the map, names in OpenStreetMap, class
     ('tigris', 'Dijlah · Tigris', ['نهر دجلة', 'دجلة', 'Dicle Nehri', 'Dicle Nehri / نهر دجلة', 'نهر دجلة (Tigris River)'], 'major'),
     ('orontes', 'al-ʿĀṣī · Orontes', ['نهر العاصي', 'العاصي', 'Asi Nehri', 'Asi Nehri - نهر العاصي'], 'mid'),
     ('litani', 'al-Līṭānī · Litani', ['نهر الليطاني', 'الليطاني'], ''),
     ('khabur', 'al-Khābūr · Khabur', ['نهر الخابور', 'Habur Çayı'], 'mid'),
     ('balikh', 'al-Balīkh', ['البليخ', 'نهر البليخ'], ''),
     ('zab1', 'al-Zāb al-Kabīr · Great Zab', ['زێی گەورە', 'ڕووباری زێی گەورە', 'نهر الزاب الاعلى', 'Great Zab River', 'زێی جەلی', 'Zap Suyu', 'Çığlı Suyu'], 'mid'),
     ('zab2', 'al-Zāb al-Ṣaghīr · Little Zab', ['زێی بچووک', 'الزاب الاسفل'], 'mid'),
     ('adhaim', 'al-ʿUẓaym', ['نهر العظيم'], ''),
     ('diyala', 'Diyālā', ['نهر ديالى', 'سیروان', 'نهر سیروان', 'ڕوباری سیروان', 'روخانه سیروان', 'رود سیروان', 'رود دیاله'], 'mid'),
     ('karun', 'Kārūn · Karun', ['رود کارون', 'کارون'], 'mid'), ('dez', 'Dez', ['دز', 'رود دز', 'رودخانه دز'], ''),
     ('karkheh', 'Karkheh', ['کرخه', 'رود کرخه', 'سیمره'], 'mid'), ('zayanda', 'Zāyanda Rūd', ['زاینده رود', 'زاینده\u200cرود'], ''),
     ('yarmuk', 'al-Yarmūk', ['نهر اليرموك', 'نهر اليرموك ירמוך', 'ירמוך'], ''), ('zarqa', 'al-Zarqāʾ', ['نهر الزرقاء'], ''),
     ('barada', 'Baradā', ['نهر بردى', 'بردى'], ''), ('quwayq', 'Quwayq', ['نهر قويق', 'قويق'], ''),
    ]
    rows = {}
    for f in glob.glob(f'{IN}/ovd/r*.pkl'):
        for x in pickle.load(open(f, 'rb')): rows[x['id']] = x
    byname = collections.defaultdict(list)
    for x in rows.values():
        g = wkb.loads(x['geometry'])
        if 'Line' in g.geom_type: byname[name(x)].extend(lines(g))
    osm = []
    for k, n, names, cls in OSM:
        ls = [l for nm in names for l in byname.get(nm, [])]
        if not ls: print('  none for', k); continue
        m = list(shapely.get_parts(shapely.line_merge(unary_union(ls)))) if len(ls) > 1 else ls
        # short breaks (an unnamed stretch, a bridge, the head of a reservoir) are closed with a straight step, up to about 9 km
        ends = [(i, e, shapely.Point(l.coords[e])) for i, l in enumerate(m) for e in (0, -1)]; grp = list(range(len(m))); br = []
        def root(i):
            while grp[i] != i: i = grp[i]
            return i
        for d_, i, j, p, q in sorted(((p.distance(q), i, j, p, q) for i, _, p in ends for j, _, q in ends if i < j and p.distance(q) < .08), key=lambda t: t[0]):
            if root(i) != root(j): grp[root(i)] = root(j); br.append(LineString([p, q])) if d_ > 1e-6 else None
        size = collections.Counter()
        for i, l in enumerate(m): size[root(i)] += KM(l)
        keep = [l for i, l in enumerate(m) if size[root(i)] > 8] + br; keep = list(shapely.get_parts(shapely.line_merge(unary_union(keep)))); s = [l.simplify(.0015) for l in keep]
        osm.append({'k': k, 'n': n, 'cls': cls, 'osm534': True, 'parts': [q for q in (dedup(r3(l.coords)) for l in s) if len(q) > 1]}); print(f"  {k}: {sum(map(KM, keep)):.0f} km in {len(keep)} pieces, {len(br)} breaks closed, {sum(len(p) for p in osm[-1]['parts'])} points")
    have += [LineString(p) for r in osm for p in r['parts'] if len(p) > 1]
    near = unary_union([l.simplify(.004).buffer(.05) for l in have]); shapely.prepare(near)
    DROP = {'Nile', 'El Bahr el Abyad', 'Bahr el Jebel', 'Albert Nile', 'Victoria Nile', 'Kagera', 'Rosetta Branch', 'Damietta Branch', 'Euphrates', 'Firat', 'Al Furat', 'Shatt al Arab', 'Abay', 'El Bahr el Azraq', 'Blue Nile',
            'Ceyhan', 'Aras', 'Amu  Darya', 'Panj', 'Pamir', 'Syr  Darya', 'Naryn', 'Karkheh'}
    GAPS = {'Tigris', 'Dicle', 'Diyala', 'Kura'}      # where the tracing has a break (a reservoir), Natural Earth's stretch is kept
    MAJOR = {'Tigris', 'Dicle', 'Indus', 'Ganges', 'Brahmaputra', 'Volga', 'Danube', 'Donau', 'Niger', 'Congo', 'Zambezi', 'Yangtze', 'Chang Jiang', 'Mekong', 'Ob', 'Yenisey', 'Lena', 'Amazonas', 'Mississippi', 'Huang', 'Amur', 'Heilong Jiang', 'Irtysh', 'Ertis', 'Ayeyarwady', 'Yarlung', 'Dihang'}
    MID = {'Jordan', 'Helmand', 'Kura', 'Harirud', 'Atrek', 'Sobat', 'Shebele', 'Shabeelle', 'Jubba', 'Genale', 'Omo', 'Atbara', 'Tekeze', 'Setit', 'Awash', 'Ural', 'Don', 'Dnipro', 'Rhine', 'Rhein', 'Sénégal', 'Bafing', 'Benue', 'Sutlej', 'Chenab', 'Jhelum', 'Tarim', 'Orange', 'Limpopo',
           'Lualaba', 'Kama', 'Missouri', 'Paraná', 'St. Lawrence', 'Mackenzie', 'Yukon', 'Murray', 'Ile', 'Yarkant', 'Qezel Owzan', 'Sefid', 'Kiz?lirmak', 'Sakarya', 'Yamuna', 'Godävari', 'Krishna', 'Salween', 'Nu', 'Zarafshon'}
    nev = json.load(open(f'{IN}/ne/ne_10m_rivers_lake_centerlines.geojson'))['features']
    buckets = collections.defaultdict(list); npt = drop = 0
    have_tree = STRtree(have)
    def snap(l):
        """a tributary's mouth that was drawn to Natural Earth's course is led on to the traced course beside it"""
        cs = list(l.coords)
        for end in (0, -1):
            p = shapely.Point(cs[end]); i = have_tree.nearest(p); d = have[i].distance(p)
            if 1e-6 < d < .06: q = have[i].interpolate(have[i].project(p)); cs.insert(0, (q.x, q.y)) if end == 0 else cs.append((q.x, q.y))
        return LineString(cs)
    for f in nev:
        if not f['geometry']: continue
        s = shape(f['geometry']); r = int(f['properties']['scalerank']); n = f['properties']['name'] or ''; inb = s.intersects(BOX)
        if not inb and not (r <= 4 and n): continue
        if n in DROP: drop += 1; continue
        ls = lines(s)
        if inb and s.intersects(near):
            L = s.length; d = s.difference(near)
            if d.length < .35 * L and n not in GAPS: drop += 1; continue
            ls = [snap(l) for l in lines(d) if l.length > (.05 if n in GAPS else .12)]
        cls = 'major' if n in MAJOR or r <= 2 else 'mid' if n in MID or r <= 5 else ''
        tier = 0 if r <= 4 or cls else 1 if r <= 6 else 2
        for l in ls:
            p = dedup(r3((l.simplify(.0012) if inb else l.simplify(.02)).coords))
            if len(p) > 1: buckets[(tier, cls)].append(p); npt += len(p)
    print('rivers: Natural Earth pieces', sum(len(v) for v in buckets.values()), 'points', npt, 'left out for traced ones', drop)
    json.dump({'rivers': [{'z': z, 'c': c, 'parts': v} for (z, c), v in sorted(buckets.items())], 'osm': osm}, open(TMP('rivers'), 'w'), ensure_ascii=False)

def lakes_():
    # ---------------- lakes ----------------
    fc = json.load(open(f'{HERE}/ne_10m_admin_0_countries.geojson'))['features']
    polys = [Polygon(p[0]).buffer(0) for f in fc for p in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates'])]; land = STRtree(polys)
    def onland(g):
        x0, y0, x1, y1 = g.bounds; P_ = [q for q in (shapely.Point(x0 + (i + .5) * (x1 - x0) / 9, y0 + (j + .5) * (y1 - y0) / 9) for i in range(9) for j in range(9)) if g.contains(q)] or [g.representative_point()]
        return sum(len(land.query(q, predicate='within')) > 0 for q in P_) / len(P_)
    V5 = STRtree([Polygon(p[0]).buffer(0) for p in json.load(open(f'{HERE}/src/caliph.json'))['sup']['polys']])
    rows = {}
    for f in glob.glob(f'{IN}/ovd/l*.pkl'):
        for x in pickle.load(open(f, 'rb')): rows[x['id']] = x
    SKIP = {'r3987743', 'r3202653', 'r8728779', 'r5901404', 'r3334885', 'w164694940'}   # the Caspian and Kara-Bogaz-Gol are the map's sea; the Aral is drawn already (Version 533)
    CLS = {'lake', 'reservoir', 'lagoon', 'oxbow'}; lk, sea_ = [], []
    for x in rows.values():
        rid = x['sources'][0]['record_id'].split('@')[0]; g = wkb.loads(x['geometry'])
        if rid in SKIP or x['class'] not in CLS or 'Polygon' not in g.geom_type: continue
        g = shapely.make_valid(g.simplify(.001)); g = unary_union([p for p in shapely.get_parts(g) if p.geom_type == 'Polygon']) if g.geom_type == 'GeometryCollection' else g
        a = AREA(g); heart = g.representative_point().within(HEART); inv5 = bool(len(V5.query(g.representative_point(), predicate='within'))); need = 200 if x['is_intermittent'] else 15 if heart else 60 if inv5 else 300
        if a < need or not g.intersects(BOX) or onland(g) < .6: continue
        (sea_ if x['is_intermittent'] else lk).append({'n': name(x), 'a': a, 'g': g, 'h': heart, 'v': inv5, 'id': rid})
    # one sheet can come twice (a lake and the basin round it): the smaller inside a larger goes
    def uniq(L):
        L.sort(key=lambda q: -q['a']); out = []
        for q in L:
            if any(q['g'].representative_point().within(o['g']) and q['g'].intersection(o['g']).area > .6 * q['g'].area for o in out): continue
            out.append(q)
        return out
    lk = uniq(lk); sea_ = [s for s in uniq(sea_) if not any(s['g'].intersection(l['g']).area > .3 * s['g'].area for l in lk)]
    ne = json.load(open(f'{HERE}/geo2.json')); t = ne['transform']; kx, ky = t['scale']; ox, oy = t['translate']; arcs = []
    for a in ne['arcs']:
        X = Y = 0; o = []
        for p in a: X += p[0]; Y += p[1]; o.append((X * kx + ox, Y * ky + oy))
        arcs.append(o)
    def ring(ix):
        o = []
        for i in ix: a = arcs[i] if i >= 0 else arcs[~i][::-1]; o += a if not o else a[1:]
        return o
    kept = []; tree = STRtree([q['g'] for q in lk]); tseas = STRtree([q['g'] for q in sea_])
    for g in ne['objects']['lakes']['geometries']:
        if g['properties']['n'] in ('South Aral Sea', 'North Aral Sea'): continue
        for pl in ([g['arcs']] if g['type'] == 'Polygon' else g['arcs']):
            if len(ring(pl[0])) < 4: continue
            q = Polygon(ring(pl[0]), [z for z in map(ring, pl[1:]) if len(z) > 3]).buffer(0)
            if any(lk[i]['g'].intersection(q).area > .1 * min(q.area, lk[i]['g'].area) for i in tree.query(q)) or any(sea_[i]['g'].intersection(q).area > .1 * q.area for i in tseas.query(q)): continue
            kept.append({'n': g['properties']['n'], 'g': q, 'a': AREA(q), 'h': False, 'ne': True})
    print('lakes from OpenStreetMap', len(lk), 'seasonal', len(sea_), 'kept from Natural Earth', len(kept), '| in the box:', sorted((round(k['a']), k['n']) for k in kept if k['g'].intersects(BOX)))
    def out(q):
        tol = .0025 if q.get('h') else .005 if q.get('v') else .015; g = q['g'] if q.get('ne') else shapely.make_valid(q['g'].simplify(tol)); r = []
        for p in shapely.get_parts(g):
            if p.geom_type != 'Polygon' or AREA(p) < (1 if q.get('h') else 4 if q.get('v') else 30): continue
            rs = [dedup(r3(p.exterior.coords))] + [dedup(r3(h.coords)) for h in p.interiors if AREA(Polygon(h)) >= (2 if q.get('h') else 8 if q.get('v') else 60)]
            rs = [z for z in rs if len(z) >= 4]
            if rs: r.append(rs)
        return r
    L = [{'n': q['n'], 'polys': out(q)} for q in lk + kept]; L = [q for q in L if q['polys']]; S = [p for q in sea_ for p in out(q)]
    cnt = lambda P: sum(len(r) for p in P for r in p)
    print('lake points', sum(cnt(q['polys']) for q in L), 'seasonal points', cnt(S)); print('largest:', [(round(q['a']), q['n']) for q in lk[:25]]); print('seasonal:', [(round(q['a']), q['n']) for q in sea_])
    json.dump({'lakes': L, 'seasonal': S}, open(TMP('lakes'), 'w'), ensure_ascii=False)
if PART in ('both', 'rivers'): rivers()
if PART in ('both', 'lakes'): lakes_()
if PART in ('both', 'join'):
    r, l = json.load(open(TMP('rivers'))), json.load(open(TMP('lakes')))
    W = {'note': 'Made by tools/v534_rivers_lakes.py: Natural Earth 10m rivers; lakes OpenStreetMap via Overture Maps 2026-12-16.0 (ODbL) and Natural Earth', 'rivers': r['rivers'], 'lakes': l['lakes'], 'seasonal': l['seasonal']}
    json.dump(W, open(f'{HERE}/src/water.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    T = json.load(open(f'{HERE}/src/traced_rivers.json')); T['rivers'] = [q for q in T['rivers'] if not q.get('osm534')] + r['osm']
    json.dump(T, open(f'{HERE}/src/traced_rivers.json', 'w'), separators=(',', ':'), ensure_ascii=False); print('water.json', os.path.getsize(f'{HERE}/src/water.json'))
