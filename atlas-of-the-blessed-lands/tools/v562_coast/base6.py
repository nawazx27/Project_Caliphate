"""stage 6: the built-in map's sheet -> sheet.json (countries as polygons on a 1e-4 grid) and outlines on a 1e-3 grid -> out.json"""
import sys; sys.argv=['x','.004','.0']; from base5 import *; import json
K=('shj','me9','grm','tib','sup'); rnd=lambda g,d: shapely.transform(g,lambda c: np.round(c,d))
def polys(g,d,mn=0):
    o=[]
    for p in shapely.get_parts(g):
        if p.geom_type!='Polygon' or p.is_empty: continue
        R=[]
        for r in [p.exterior,*p.interiors]:
            c=np.round(shapely.get_coordinates(r),d); c=c[np.r_[True,np.any(c[1:]!=c[:-1],1)]]
            if len(c)<4 or abs(shapely.Polygon(c).area)<1e-7:
                if not R: break
                continue
            ccw=shapely.is_ccw(shapely.linearrings(c)); c=c if ccw==(not R) else c[::-1]; R.append([[round(a,d),round(b,d)] for a,b in c.tolist()])
        if R: o.append(R)
    return o
if __name__=='__main__':
    with Pool(3) as p: r=p.map(un,sorted(S.items(),key=lambda a:-len(a[1])),chunksize=1)
    lab=np.concatenate([np.full(len(w),l) for l,w in r]); G=shapely.from_wkb(np.concatenate([w for l,w in r]))
    ar=shapely.area(G)*12391*np.cos(np.radians(shapely.get_y(shapely.centroid(G)))); k=(((lab&31)>0)&(ar>.08))|(ar>1)
    for i in np.unique(lab>>5):
        w=np.where((lab>>5)==i)[0]
        if k[w].sum()<8: k[w[np.argsort(-ar[w])[:10]]]=True
    lab,G=lab[k],G[k]
    s=shapely.coverage_simplify(G,.004); print('pieces',len(s),'points',shapely.get_num_coordinates(s).sum(),round(time.time()-t0),flush=True)
    names=pickle.load(open('inl.pkl','rb'))['names']; L={}
    for i in np.unique(lab>>5):
        g=shapely.get_parts(shapely.coverage_union_all(s[(lab>>5)==i])); L[int(i)-1]=polys(g,4)
    F=feats('geo2_v561.json'); q=[i for i in range(len(names)) if i not in L and not F[i][2].is_empty]; print('from the old map:',[names[i][1] for i in q])
    for i in q:
        if names[i][1]=='Sint Maarten': j=[k for k in range(len(names)) if names[k][1]=='St-Martin'][0]; L[j]=polys(F[j][2],4)
        L[i]=polys(F[i][2],4)
    json.dump([dict(id=names[i][0],n=names[i][1],polys=p) for i,p in L.items()],open('sheet.json','w'),separators=(',',':')); missing=[names[i][1] for i in range(len(names)) if i not in L]; print('countries',len(L),'missing',missing)
    C=json.load(open('cal561.json')); O={}
    SEA={}   # V1's old patches over gulfs are left out: the outline follows the shore, as the other four do
    for b,v in enumerate(K):
        u=shapely.coverage_union_all(s[((lab>>b)&1)>0])
        if v in SEA: u=shapely.union_all([u]+SEA[v])
        O[v]=polys(u,3); print(v,len(O[v]),'pieces',sum(len(r) for p in O[v] for r in p),'points (before',len(C[v]['polys']),sum(len(r) for p in C[v]['polys'] for r in p),')',flush=True)
    json.dump(O,open('out.json','w'),separators=(',',':')); print('DONE',round(time.time()-t0))
