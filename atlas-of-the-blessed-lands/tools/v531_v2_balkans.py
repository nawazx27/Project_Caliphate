"""Version 531 (Nawaz: "Add in v2 bosnia and herzegovina, Croatia, Albania, Montenegro, north Macedonia, Serbia, Bulgaria").
Adds those seven countries whole to V2 (CALIPH.me9) with tools/v483_v2_whole_country.py, and Kosovo whole too: with the seven in,
Kosovo would be a pocket wholly surrounded by V2 land (no-gaps rule for pockets made by lands he adds). Then adds their rows
to V2's country list (copied from V3's). Run tools/v386_areas_ellipsoid.py after."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, '..')
NAMES = ['Bosnia and Herz.', 'Croatia', 'Albania', 'Montenegro', 'North Macedonia', 'Serbia', 'Bulgaria', 'Kosovo']
subprocess.check_call([sys.executable, os.path.join(HERE, 'v483_v2_whole_country.py')], env={**os.environ, 'KEY': 'me9', 'CTRY': ','.join(NAMES), 'DIR': P})
F = os.path.join(P, 'src/caliph.json'); C = json.load(open(F))
have = {r['n'] for r in C['me9']['states']}
add = [dict(r) for r in C['grm']['states'] if r['n'] in NAMES and r['n'] not in have]
for r in add:
    if r['n'] == 'Kosovo': r['n'] = 'Kosovo (enclosed by Serbia, Montenegro, Albania and North Macedonia: no-gaps rule)'
C['me9']['states'] = sorted(C['me9']['states'] + add, key=lambda r: -r['km2'] * r['pct'])
print('rows added:', [r['n'] for r in add])
json.dump(C, open(F + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F + '.tmp', F)
