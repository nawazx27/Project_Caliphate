"""stage 4: per 5-degree cell: faces -> country and outline bits -> arcs with what lies left and right -> cell/x_y.pkl"""
from base import *; import pickle,glob,os,time,sys,pyarrow.parquet as pq
from multiprocessing import Pool
K=('shj','me9','grm','tib','sup'); G=5e-5; Q=1.2345; t0=time.time()
P=shapely.from_wkb(np.load('noded.npy',allow_pickle=True)); b=shapely.bounds(P); mid=(b[:,:2]+b[:,2:])/2
ongr=((np.abs(b[:,0]-b[:,2])<1e-9)&(np.abs((b[:,0]-Q)/5-np.round((b[:,0]-Q)/5))<1e-7))|((np.abs(b[:,1]-b[:,3])<1e-9)&(np.abs((b[:,1]-Q)/5-np.round((b[:,1]-Q)/5))<1e-7))
D=pickle.load(open('inl.pkl','rb')); cells=D['cells']; names=D['names']; F=[f[2] for f in feats('geo2_v561.json')]; FT=shapely.STRtree(F)
C=json.load(open('cal561.json')); O=[outline(C[v]['polys']) for v in K]; OP=[shapely.get_parts(o) for o in O]; [shapely.prepare(o) for o in OP]; OT=[shapely.STRtree(p) for p in OP]
EX=np.array([shapely.make_valid(Polygon(p[0])) for p in C['extraLand']['polys']],object); ET=shapely.STRtree(EX)
bx={tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in glob.glob('land/*.wkb')}
# countries of islands: Overture's country areas (OpenStreetMap)
iso={}
for f in json.load(open(RT+'ne_10m_admin_0_countries.geojson'))['features']:
    p=f['properties']; n3=p['ISO_N3']; i=n3 if n3 and n3!='-99' else p['ADM0_A3']; a=p.get('ISO_A2_EH') or p['ISO_A2']
    if a and a!='-99' and a not in iso:
        ix=[k for k,(q,n) in enumerate(names) if q==i]; 
        if ix: iso[a]=ix[0]
q=pq.read_table('countries.parquet'); FR=iso.get('FR'); OC=[];OG=[];
for a,cl,g in zip(q['country'].to_pylist(),q['class'].to_pylist(),q['geometry'].to_pylist()):
    i=iso.get(a,FR if a in('YT','RE','TF') else None)
    if i is None: continue
    for p in shapely.get_parts(shapely.from_wkb(g)): OC.append((i,cl)); OG.append(p); 
    if a in('FJ','NZ','RU','US','KI','TV'): 
        for p in shapely.get_parts(shapely.from_wkb(g)):
            if p.bounds[0]<-169: OC.append((i,cl)); OG.append(shapely.transform(p,lambda c:c+[360,0]))
OGT=shapely.STRtree(OG)
import functools
@functools.lru_cache(3)
def land(a,b): return shapely.from_wkb(open('land/%d_%d.wkb'%(a,b),'rb').read())
def ctry(pt):
    h=[OC[i] for i in OGT.query(pt,predicate='intersects')]; l=[i for i,c in h if c=='land']; return (l or [i for i,c in h] or [None])[0]
def chunks(g):
    o=[]
    for l in shapely.get_parts(shapely.boundary(g)) if not g.is_empty else []:
        for m in (shapely.get_parts(l) if l.geom_type!='LineString' else [l]):
            c=shapely.get_coordinates(m); o+=[shapely.linestrings(c[a:a+41]) for a in range(0,len(c)-1,40)]
    return shapely.STRtree(o)
TR={k:(chunks(w[1]),chunks(shapely.make_valid(shapely.difference(F[k[1]],w[1])))) for k,w in cells.items() if w[0]==2}
dd=lambda t,pt: 99. if len(t)==0 else shapely.distance(pt,t.geometries[t.nearest(pt)])
def ov(g,f,a):
    if shapely.contains_properly(g,f): return a
    if not shapely.intersects(g,f): return 0
    if shapely.get_num_coordinates(f)<400:
        b=f.bounds
        try: g=shapely.make_valid(shapely.clip_by_rect(g,b[0]-1e-4,b[1]-1e-4,b[2]+1e-4,b[3]+1e-4))
        except shapely.errors.GEOSException: pass
    return shapely.intersection(g,f).area
def maskwhole(i): return sum(1<<k for k,v in enumerate(K) if cells.get((v,i),(0,))[0]==1)
def one(c):
    X,Y=c; x=X+Q; y=Y+Q; B=shapely.box(x,y,x+5,y+5); s=np.where((mid[:,0]>=x-1e-7)&(mid[:,0]<=x+5+1e-7)&(mid[:,1]>=y-1e-7)&(mid[:,1]<=y+5+1e-7))[0]; E=P[s]; og=ongr[s]
    fs=shapely.get_parts(shapely.polygonize(E))
    if len(fs)==0: return c,0,0,0,0,len(E),0
    rp=shapely.point_on_surface(fs)
    NC=[(i,shapely.make_valid(shapely.clip_by_rect(F[i],x-.01,y-.01,x+5.01,y+5.01))) for i in FT.query(B)]; NC=[(i,g) for i,g in NC if not g.is_empty]
    L=[]
    for a in {int(np.floor((x-.01)/10)*10),int(np.floor((x+5.01)/10)*10)}:
        for b_ in {int(np.floor((y-.01)/10)*10),int(np.floor((y+5.01)/10)*10)}:
            w=(max(x-.01,a),max(y-.01,b_),min(x+5.01,a+10),min(y+5.01,b_+10))
            if w[2]<=w[0] or w[3]<=w[1]: continue
            L+=list(shapely.get_parts(shapely.clip_by_rect(land(a,b_),*w))) if (a,b_) in bx else [q for i,g in NC for q in shapely.get_parts(shapely.make_valid(shapely.clip_by_rect(g,*w)))]
    L=np.array([q for q in L if not q.is_empty and q.geom_type=='Polygon'],object)
    lab=np.zeros(len(fs),int); new=[]
    if len(L):
        LT=shapely.STRtree(L); h=LT.query(rp,predicate='intersects'); ld=np.zeros(len(fs),bool); ld[h[0]]=True
        ar=shapely.area(fs)
        for j in np.where(~ld&(ar<3e-6))[0]:
            a=sum(shapely.intersection(L[m],fs[j]).area for m in LT.query(fs[j]) if shapely.get_num_coordinates(L[m])<20000)
            if a>.5*ar[j]: ld[j]=True
        NG=np.array([g for i,g in NC],object); NT=shapely.STRtree(NG) if len(NC) else None; shapely.prepare(NG); OC_={}
        for j in np.where(ld)[0]:
            f=fs[j]; o={}
            if NT is not None:
                cand=[m for m in NT.query(f) if shapely.intersects(NG[m],f)]
                if len(cand)==1 and shapely.contains_properly(NG[cand[0]],rp[j]) and ar[j]>.5: o={cand[0]:ar[j]}
                else:
                    for m in cand: o[m]=o.get(m,0)+ov(NG[m],f,ar[j])
            tot=sum(o.values()); free=ar[j]<.5 and not shapely.intersects(f,B.exterior)
            if tot>(.5 if free and ar[j]<.05 else .02)*ar[j]:
                m=max(o,key=o.get); i=NC[m][0]; M=maskwhole(i); isn=0
            else:
                i=ctry(rp[j]); isn=1
                if i is None:
                    i=int(FT.nearest(rp[j])) if tot==0 else NC[max(o,key=o.get)][0]; isn=2
                M=maskwhole(i)
            inex=sum(shapely.intersection(EX[e],f).area for e in ET.query(f) if shapely.intersects(EX[e],f)) if isn else 0
            for kk,v in enumerate(K):
                st,OUT=cells.get((v,i),(0,None))
                if st==1: continue
                ino=lambda: sum(ov(OP[kk][e],f,ar[j]) for e in OT[kk].query(f) if shapely.intersects(OP[kk][e],f))
                if isn and inex>.3*ar[j]:
                    if ino()>.3*ar[j]: M|=1<<kk
                elif st==2:
                    if isn: ok=dd(TR[v,i][0],rp[j])>dd(TR[v,i][1],rp[j]) if ar[j]<1 else False
                    else:
                        m_=max(o,key=o.get)
                        if (v,m_) not in OC_: OC_[v,m_]=shapely.make_valid(shapely.clip_by_rect(OUT,x-.01,y-.01,x+5.01,y+5.01)); OC_[v,m_]=shapely.intersection(OC_[v,m_],NG[m_]); shapely.prepare(OC_[v,m_])
                        ok=ov(OC_[v,m_],f,ar[j])<.5*o[m_]
                    if ok: M|=1<<kk
            for z in (1,2,3): M|=((M>>z)&1)<<(z+1)   # V3 holds all of V2, V4 all of V3, V5 all of V4
            lab[j]=(i+1)<<5|M
            if isn: new.append((isn,i,M,ar[j]*12391*np.cos(np.radians(rp[j].y)),round(rp[j].x,4),round(rp[j].y,4)))
    # sides of every arc
    KX=1<<24; ky=lambda a:((np.round(a[:,0]/G).astype(np.int64)+KX)<<26)+(np.round(a[:,1]/G).astype(np.int64)+KX)
    tm=time.time(); ks=[];vs=[]
    for j,f in enumerate(fs):
        for rn,ho in [(f.exterior,0)]+[(r,1) for r in f.interiors]:
            c_=shapely.get_coordinates(rn); ccw=shapely.is_ccw(rn)
            if ccw==bool(ho): c_=c_[::-1]
            ks.append(np.stack([ky(c_[:-1]),ky(c_[1:])],1)); vs.append(np.full(len(c_)-1,j))   # face on the left
    ks=np.concatenate(ks); vs=np.concatenate(vs); dct=dict(zip(map(tuple,ks.tolist()),vs.tolist())); arcs=[]; bad=0; grd=[]
    for e,o_ in zip(E,og):
        c_=shapely.get_coordinates(e); q=ky(c_); l=dct.get((int(q[0]),int(q[1]))); r=dct.get((int(q[1]),int(q[0])))
        if o_: grd.append((np.round(c_/G).astype(np.int64),None if l is None else int(lab[l]),None if r is None else int(lab[r]))); continue
        if l is None and r is None: bad+=1; continue
        a=lab[l] if l is not None else 0; b_=lab[r] if r is not None else 0
        if a!=b_: arcs.append((np.round(c_/G).astype(np.int64),int(a),int(b_)))
    cn=next((int(lab[j]) for j,f in enumerate(fs) if shapely.intersects(f,shapely.Point(x+1e-6,y+1e-6))),0)
    pickle.dump(dict(arcs=arcs,grid=grd,corner=cn,faces=[(shapely.to_wkb(f),int(l)) for f,l in zip(fs,lab) if l],new=new),open(f'cell/{X}_{Y}.pkl','wb'))
    return c,len(fs),int((lab>0).sum()),len(arcs),sum(len(a[0]) for a in arcs),bad,len(new)
if __name__=='__main__':
    os.makedirs('cell',exist_ok=True); cs=[(x,y) for x in range(-175,191,5) for y in range(-95,90,5)]
    n=np.zeros(len(cs)); ix={c:i for i,c in enumerate(cs)}
    for (a,b_),w in zip(np.floor((mid-Q)/5-1e-9).astype(int)*5,shapely.get_num_coordinates(P)):
        if (a,b_) in ix: n[ix[a,b_]]+=w
    if len(sys.argv)>1: cs=[tuple(map(int,a.split(','))) for a in sys.argv[1:]]
    else: cs=[c for _,c in sorted(zip(-n,cs))]
    print(len(cs),'cells, load',round(time.time()-t0),flush=True)
    with Pool(4) as p: r=p.map(one,cs,chunksize=1)
    print('faces',sum(a[1] for a in r),'land',sum(a[2] for a in r),'arcs',sum(a[3] for a in r),'points',sum(a[4] for a in r),'unplaced',sum(a[5] for a in r),'new islands',sum(a[6] for a in r),round(time.time()-t0),'s DONE')
