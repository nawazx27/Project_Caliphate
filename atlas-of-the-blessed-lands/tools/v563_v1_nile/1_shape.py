"""Version 563: V1's African piece, its red-line sketch put on the map, and the first trial of scaling (run in a folder beside land/, the folder of tools/v562_coast/ORDER.md)"""
import sys,json; sys.path.insert(0,'../land'); from base import *; import shapely.affinity as AFF, pickle
from PIL import Image
from scipy import ndimage as nd
R=RT; O=(23.982,22.0); K=1186/921; merc=lambda y:np.degrees(np.log(np.tan(np.pi/4+np.radians(y)/2))); inv=lambda m:np.degrees(2*np.arctan(np.exp(np.radians(m)))-np.pi/2)
im=np.asarray(Image.open('/root/.claude/uploads/e227bf79-e0c6-5974-a79a-4f0672b36775/53c1cc32-image.jpg').convert('RGB')).astype(int)
r=(im[...,0]>190)&(im[...,1]<110)&(im[...,2]<80); r=nd.binary_dilation(r,iterations=14); r=nd.binary_erosion(nd.binary_fill_holes(r),iterations=14)
ys,xs=np.nonzero(r); ll=lambda x,y:(20+(x/K-57)/25.27,inv((1465-y/K)/25.27)); 
import rasterio.features as rf; from shapely.geometry import shape
L=max((shape(g) for g,v in rf.shapes(r.astype('u1')) if v),key=lambda g:g.area); loop=shapely.transform(L.simplify(2),lambda c:np.column_stack(ll(c[:,0],c[:,1]))); print('loop',[round(q,2) for q in loop.bounds])
F={f[1]:f[2] for f in feats('geo2_v561.json' if 0 else '../land/geo2_v561.json')}; C=json.load(open('../land/cal561.json')); V=outline(C['shj']['polys']); V9=outline(json.load(open('../land/cal559.json'))['cau']['polys'])
AS={'Yemen','Saudi Arabia','Oman','Israel','Palestine','Jordan','Iran','Iraq'}
AF=shapely.union_all([g for n,g in F.items() if n not in AS and g.intersects(shapely.box(12,-14,52,23))]); B=PO(V.intersection(shapely.box(12,-10,52,22)).intersection(AF).difference(F['Libya']))
ps=[p for p in shapely.get_parts(B)]; B0=max(ps,key=lambda p:p.area); print('pieces',len(ps),round(B0.area,1))
nl=[r for r in json.load(open(R+'src/four_rivers.json'))['rivers'] if r['k']=='nile'][0]['parts']; N=shapely.union_all([shapely.linestrings(c) for c in nl if len(c)>1])
LK={f['properties'].get('name'):shape(f['geometry']).buffer(0) for f in json.load(open(R+'lakes.geojson'))['features']}; LK={n:LK[n] for n in('Lake Victoria','Lake Kyoga','Lake Albert','Lake Tana')}
H=shapely.union_all([N.buffer(.02),*LK.values()]).difference(V.buffer(.04)); lo,hi=1,2.6
for _ in range(20):
    m=(lo+hi)/2; T=AFF.scale(B0,m,m,origin=O).buffer(.002)
    if H.difference(T).area<1e-5: hi=m
    else: lo=m
print('scale',hi); T=AFF.scale(B0,hi,hi,origin=O)
H2=N.buffer(.001).difference(V.buffer(.04)); 
pickle.dump(dict(loop=loop,T=T,s=hi,B0=B0,V=V,AF=AF,N=N,V9=V9),open('sh.pkl','wb'))
