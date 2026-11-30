"""Version 512 (Nawaz, on al-Rass: "Is the river drawn correctly"). The Aras (Araxes; al-Rass of the Arabic geographers, and of one tafsir view on
al-Furqan 25:38 from Ibn Abbas) was drawn from Natural Earth, which starts it near 43.5 E and leaves out its upper course in Turkiye. It is traced here
end to end from OpenStreetMap (Overture Maps 2026-10-21.0, base/water class river, fetched to $RIV/v430_rivers_aras.parquet) with the same graph
method as the four rivers (tools/v430_trace_rivers.py): from its source in the Bingol mountains south of Erzurum to its confluence with the Kura at
Sabirabad, and written to src/traced_rivers.json (drawn by src/eng_b.js in place of the base map's Aras)."""
import os, json, re
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(HERE, 'tools/v430_trace_rivers.py')).read()
exec(src[:src.index('R = {}')])   # load(), build(), path() of Version 430
print('Aras (al-Rass)')
segs = load('aras', r'^(Aras|Araks|Araz|Apaqs|Արաքս|آراز|ارس)', r'Karasu|Qarasu')
g = path(segs, (41.28, 39.50), (48.45, 40.02)).simplify(0.0015)
parts = [[[round(x, 3), round(y, 3)] for x, y in l.coords] for l in getattr(g, 'geoms', [g])]
out = {'n': 'Rivers traced end to end from OpenStreetMap (Overture Maps 2026-10-21.0); drawn in place of the base map line of the same name',
       'rivers': [{'k': 'aras', 'n': 'al-Rass · Aras', 'base': 'Aras', 'parts': parts}]}
json.dump(out, open(os.path.join(HERE, 'src/traced_rivers.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('aras parts', len(parts), 'points', sum(len(p) for p in parts), 'bounds', [round(v, 2) for v in g.bounds])
