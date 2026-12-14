"""Version 526 (Nawaz: "Revert back to previous version", then chose "18.43 E, keep the islets").
V1 (shj) is restored to its Version 523 shape (Libyan meridian at 18.43 E; As Sidr outside again) from git commit cabf992,
then tools/v525_v1_levant_whole.py is run on it so the Greek and Cypriot islets of Version 525 stay in.
Do not rerun tools/v524_v1_libya_1820.py unless he asks. Run v386_areas_ellipsoid.py after."""
import json, os, subprocess
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
old = json.loads(subprocess.check_output(['git', 'show', 'cabf992:./src/caliph.json'], cwd=HERE))['shj']
F_ = os.path.join(HERE, 'src/caliph.json'); C = json.load(open(F_))
print('shj', C['shj']['km2'], '-> Version 523 shape', old['km2'])
C['shj'] = {**C['shj'], 'polys': old['polys'], 'km2': old['km2']}
json.dump(C, open(F_ + '.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(F_ + '.tmp', F_)
subprocess.check_call(['python3', os.path.join(HERE, 'tools/v525_v1_levant_whole.py')])
