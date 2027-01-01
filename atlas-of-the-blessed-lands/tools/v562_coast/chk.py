from base import *
S={(a['id'],a['n']):a['polys'] for a in json.load(open('sheet.json'))}; F=feats('geo2_v561.json'); km=lambda g:0 if g.is_empty else g.area*12391*np.cos(np.radians(g.centroid.y)); r=[]
for i,n,g in F:
    q=S.get((i,n),[]); G=outline(q) if q else shapely.Polygon(); a,b=km(g),km(G); r.append((abs(b-a)/max(a,1),abs(b-a),n,round(a,1),round(b,1),shapely.get_num_geometries(g),len(q)))
r.sort(reverse=True); print('relative'); [print(*x[2:]) for x in r[:42]]; r.sort(key=lambda x:-x[1]); print('absolute'); [print(*x[2:]) for x in r[:32]]
