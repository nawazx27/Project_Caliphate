"""Version 516 (Nawaz, after the Amu Darya, Syr Darya and Aral Sea pages: "Draw both of the rivers and sea accurately and make sure they are end to end").
Traces Jayḥūn (the Amu Darya) and Sayḥūn (the Syr Darya) end to end from OpenStreetMap (Overture Maps 2026-10-21.0, base/water class river and
stream, fetched for 58-79 E, 36.5-47 N to $RIV/v430_rivers_ca.parquet), with the same graph method as the four rivers (tools/v430_trace_rivers.py):
  Amu Darya: the Pamir River from Lake Zorkul, the Panj, then the Amu Darya and its delta channels to the 1960 shore of the Aral Sea;
             and its other source stream, the Kyzylsu (Alay Valley, Kyrgyzstan), the Surkhob and the Vakhsh, to the Panj confluence;
  Syr Darya: the Naryn from its head stream the Taragay (Petrov glacier, Tian Shan) to the Kara Darya confluence in Fergana, then the Syr Darya to
             the North Aral Sea; and the Kara Darya from the meeting of the Tar and the Kara-Kulja (both drawn to their heads) to the Naryn.
Written into src/traced_rivers.json (keeps the al-Rass and upper-Aras entries of tools/v512_trace_aras.py); the page draws them in place of the base
map's shorter lines ('Amu  Darya', 'Panj', 'Pamir', 'Syr  Darya', 'Naryn').
Usage: RIV=<folder with v430_rivers_ca.parquet> python3 tools/v516_trace_central_asia.py"""
import os, json, re, shapely, numpy as np
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(HERE, 'tools/v430_trace_rivers.py')).read()
exec(src[:src.index('R = {}')])   # load(), build(), path() of Version 430

def head(segs, pat, box, side):
    """the far end of the named lines matching pat inside box (W,S,E,N): side 'e' = easternmost end, 'n' = northernmost..."""
    pts = [p for n, c, f in segs if f == 1.0 and re.search(pat, n, re.I) for p in (c[0], c[-1])
           if box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]]
    if not pts: raise SystemExit('no head for ' + pat)
    k = {'e': lambda p: p[0], 'w': lambda p: -p[0], 'n': lambda p: p[1], 's': lambda p: -p[1]}[side]
    p = max(pts, key=k); print('      head of %s at %.3f E %.3f N' % (pat, p[0], p[1])); return tuple(p)

AMU = r'(Amu ?dar|Amudar|Ámiwd|Amyder|Амудар|Pamir River|^Памир|Панҷ|Panj|Пяндж)'
VAK = r'(Vakhsh|Вахш|Surkhob|Сурхоб|Кызылсу|Kyzylsu|Kysylsu|Кызыл-?Суу|Kyzyl-Suu|Qizilsuv)'
print('Amu Darya: the Pamir River from Lake Zorkul to the Aral Sea')
SA = load('ca', AMU + '|' + VAK, r'(Pamir-i-Tang|канал|canal|Dargohi)')
src_pamir = head(SA, r'(Pamir River|^Памир)', (73.0, 37.0, 74.2, 37.7), 'e')
mouth_amu = head(SA, r'(Amu ?dar|Amudar|Ámiwd|Amyder|Амудар)', (58.5, 43.0, 60.5, 44.6), 'n')
amu = path(SA, src_pamir, mouth_amu)
print('Amu Darya: on through its delta channels to the shore of 1960 (OSM names its last arms Amudaryo and Akdarya)')
SD = load('ca', AMU + r'|Akdar|Oqdar|Aqdar|Qipshaq|Qazaqdar', r'(Zarafsh|канал|canal)')
amu = linemerge(unary_union([amu, path(SD, mouth_amu, (59.297, 43.780))]))   # a channel end inside the 1960 sea (tools/v516_aral_1960.py), ~32 km on
print('Vakhsh: the Kyzylsu from the Alay Valley to the Panj')
src_vak = head(SA, r'(Кызылсу|Kyzylsu|Kysylsu|Кызыл-?Суу|Kyzyl-Suu)', (71.0, 38.8, 73.5, 40.0), 'e')   # west of the Alay watershed (east of it the Kyzylsu of Kashgar flows the other way)
vak = path(SA, src_vak, (68.30, 37.11))

SYR = r'(Syr ?Dar|Sirdar|Сырдар|Сирдар|^Нарын|\| Naryn|Тарагай|Taragay)'
KAR = r'(Qoradaryo|Kara Darya|Карадарья|^Тар \||Кара-Кулжа|Kara-Kulja|Каракульджа|Karakul[dj]?ja)'
print('Syr Darya: the Naryn from the Taragay to the North Aral Sea')
SS = load('ca', SYR + '|' + KAR, r'(Малый Нарын|Smaller Naryn|Taragaysoy|Zarafsh|Chirch|Chirciq|Доусыр|канал|canal|Каракульджа-?сай)')
src_nar = head(SS, r'(Тарагай|Taragay)', (77.0, 41.3, 78.6, 42.2), 'e')
mouth_syr = head(SS, r'(Syr ?Dar|Sirdar|Сырдар)', (60.5, 45.6, 62.0, 46.5), 'w')
syr = path(SS, src_nar, mouth_syr)
print('Kara Darya: from the Tar and the Kara-Kulja to the Naryn')
conf = head(SS, r'(Qoradaryo|Kara Darya|Карадарья)', (71.0, 40.5, 72.5, 41.2), 'w')
src_tar = head(SS, r'^Тар \|', (73.3, 40.0, 74.6, 40.9), 'e')
src_kk = head(SS, r'(Кара-Кулжа|Kara-Kulja|Каракульджа|Karakul[dj]?ja)', (73.0, 40.0, 74.8, 41.3), 'e')
kar = linemerge(unary_union([path(SS, src_tar, conf), path(SS, src_kk, conf)]))

def chain(g, tol=0.05):
    """join the path's pieces end to end into as few lines as possible (always the nearest piece, ends within ~5 km; the path itself
    already bridges such gaps), so the page draws one continuous line: its simplifier drops very short separate pieces when zoomed out"""
    parts = sorted([list(l.coords) for l in getattr(g, 'geoms', [g])], key=len, reverse=True); out = []
    d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    while parts:
        cur = parts.pop(0)
        while parts:
            best = min(((d(cur[-1], q[0]), i, 'tf') for i, q in enumerate(parts)), default=None)
            for i, q in enumerate(parts):
                for dd, how in ((d(cur[-1], q[0]), 'tf'), (d(cur[-1], q[-1]), 'tr'), (d(cur[0], q[-1]), 'hf'), (d(cur[0], q[0]), 'hr')):
                    if dd < best[0]: best = (dd, i, how)
            if best[0] > tol: break
            q = parts.pop(best[1]); how = best[2]
            cur = cur + q if how == 'tf' else cur + q[::-1] if how == 'tr' else q + cur if how == 'hf' else q[::-1] + cur
        out.append(LineString(cur))
    return MultiLineString(out) if len(out) > 1 else out[0]
def P(g): g = chain(g).simplify(0.0015); return [[[round(x, 3), round(y, 3)] for x, y in l.coords] for l in getattr(g, 'geoms', [g])]
J = os.path.join(HERE, 'src/traced_rivers.json'); out = json.load(open(J))
out['rivers'] = [r for r in out['rivers'] if r['k'] not in ('amu', 'vakhsh', 'syr', 'karadarya')] + [
    {'k': 'amu', 'n': 'Jayḥūn · Amu Darya (with the Panj and the Pamir River, from Lake Zorkul)', 'base': ['Amu  Darya', 'Panj', 'Pamir'], 'cls': 'major', 'parts': P(amu)},
    {'k': 'vakhsh', 'n': 'Vakhsh (with the Surkhob and the Kyzylsu, from the Alay Valley) · source stream of the Amu Darya', 'cls': 'mid', 'parts': P(vak)},
    {'k': 'syr', 'n': 'Sayḥūn · Syr Darya (with the Naryn and the Taragay, from the Tian Shan)', 'base': ['Syr  Darya', 'Naryn'], 'cls': 'major', 'parts': P(syr)},
    {'k': 'karadarya', 'n': 'Kara Darya (with the Tar and the Kara-Kulja) · source stream of the Syr Darya', 'cls': 'mid', 'parts': P(kar)}]
json.dump(out, open(J, 'w'), separators=(',', ':'), ensure_ascii=False)
GD2 = __import__('pyproj').Geod(ellps='WGS84')
for k, g in (('Amu Darya from Zorkul', amu), ('Vakhsh from the Alay', vak), ('Syr Darya from the Taragay', syr), ('Kara Darya with headstreams', kar)):
    print('%-28s %5.0f km  bounds %s' % (k, GD2.geometry_length(g) / 1000, [round(v, 2) for v in g.bounds]))
