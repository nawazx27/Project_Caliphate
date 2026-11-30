"""Version 512 (Nawaz, on al-Rass: "Is the river drawn correctly"). The Aras (Araxes; al-Rass of the Arabic geographers, and of one tafsir view on
al-Furqan 25:38 from Ibn Abbas) was drawn from Natural Earth, which starts it near 43.5 E and leaves out its upper course in Turkiye. It is traced here
end to end from OpenStreetMap (Overture Maps 2026-10-21.0, base/water class river, fetched to $RIV/v430_rivers_aras.parquet) with the same graph
method as the four rivers (tools/v430_trace_rivers.py): from its source in the Bingol mountains south of Erzurum to its confluence with the Kura at
Sabirabad, and written to src/traced_rivers.json (drawn by src/eng_b.js in place of the base map's Aras)."""
import os, json, re, shapely
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(HERE, 'tools/v430_trace_rivers.py')).read()
exec(src[:src.index('R = {}')])   # load(), build(), path() of Version 430
print('Aras, full course')
segs = load('aras', r'^(Aras|Araks|Araz|Apaqs|Արաքս|آراز|ارس)', r'Karasu|Qarasu')
full = path(segs, (41.28, 39.50), (48.45, 40.02))
# Version 513 (Nawaz, with Britannica's Aras map: "The dark river line is al rass"): al-Rass is drawn as Britannica's dark line, the Akhurian
# (Arpacay) from Lake Arpi down the Turkiye-Armenia border to the Aras, then the Aras to the Kura; the Aras above the confluence (Turkiye) stays an
# ordinary river line
print('Akhurian (Arpacay)')
ak = path(load('aras', r'(Akhur|Ախուր|Arpaçay)', r'Արփա \\| Arpa$'), (43.78, 41.05), (43.66, 40.13))
upper = path(segs, (41.28, 39.50), (43.66, 40.13))   # the Aras down to the Akhurian confluence
lower = path(segs, (43.66, 40.13), (48.45, 40.02))   # and on to the Kura
fm = full
rass = linemerge(unary_union([ak, lower]))
def P(g): g = g.simplify(0.0015); return [[[round(x, 3), round(y, 3)] for x, y in l.coords] for l in getattr(g, 'geoms', [g])]
out = {'n': 'Rivers traced end to end from OpenStreetMap (Overture Maps 2026-10-21.0); drawn in place of the base map line of the same name',
       'rivers': [{'k': 'rass', 'n': 'al-Rass · Aras (the Akhurian and the Aras, as Britannica draws it)', 'base': 'Aras', 'cls': 'major rass', 'parts': P(rass)},
                  {'k': 'aras_upper', 'n': 'Aras, upper course in Türkiye', 'base': 'Aras', 'cls': 'mid', 'parts': P(upper)}]}
json.dump(out, open(os.path.join(HERE, 'src/traced_rivers.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
GD2 = __import__('pyproj').Geod(ellps='WGS84')
print('al-Rass line km', round(GD2.geometry_length(rass) / 1000), '| upper Aras km', round(GD2.geometry_length(upper) / 1000), '| full Aras km', round(GD2.geometry_length(fm) / 1000))
