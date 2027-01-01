set -e; cd /tmp/claude-0/s/179990649047/scratchpad/land; R=/home/user/Project_Caliphate/atlas-of-the-blessed-lands
python3 base6.py | tail -7; (python3 cells_js.py | cut -c1-200) & cp geo2_v561.json $R/geo2.json; node basemap.js $R $PWD 5e-3 1e-1; wait
python3 - <<'P'
import json
C=json.load(open('cal561.json')); O=json.load(open('out.json'))
for k,v in O.items(): C[k]['polys']=v
C['extraLand']['polys']=[]; C['extraLand']['note562']='Version 562: these islets are part of the base map itself now'
json.dump(C,open('/home/user/Project_Caliphate/atlas-of-the-blessed-lands/src/caliph.json','w'),separators=(',',':'),ensure_ascii=False)
P
