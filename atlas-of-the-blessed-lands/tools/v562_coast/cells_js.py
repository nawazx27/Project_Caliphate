"""cell/*.pkl -> coast/*.js: one small file per 5-degree cell; coast/index.json"""
import pickle,glob,os,json,numpy as np
def enc(v):
    v=~(v<<1) if v<0 else v<<1; t=''
    while v>=32: t+=chr((32|(v&31))+63); v>>=5
    return t+chr(v+63)
FL={}; S={}; G=5e-5; out='coast'; os.makedirs(out,exist_ok=True); [os.remove(f) for f in glob.glob(out+'/*')]; idx={}; big=[]; names=pickle.load(open('inl.pkl','rb'))['names']
for f in sorted(glob.glob('cell/*.pkl')):
    n=os.path.basename(f)[:-4]; X,Y=map(int,n.split('_')); d=pickle.load(open(f,'rb')); A=d['arcs']
    if not A: idx[n]=d['corner']; continue
    ox,oy=round((X+1.2345)/G),round((Y+1.2345)/G); ls=sorted({a[1] for a in A}|{a[2] for a in A}); li={l:i for i,l in enumerate(ls)}; t=[]
    for p,l,r in A:
        q=p-np.array([ox,oy]); dq=np.diff(q,axis=0); t.append(enc(li[l])+enc(li[r])+enc(len(p))+enc(int(q[0,0]))+enc(int(q[0,1]))+''.join(enc(a)+enc(b) for a,b in dq.tolist()))
    s='__coast('+json.dumps([n,d['corner'],ls,''.join(t)],separators=(',',':'))+')'; S[n]=s; big.append((len(s),n))
# a big cell is a file of its own; the others go together by 10-degree blocks, and the small blocks by 50 x 40 degrees; the files are numbered
c=lambda n,w,h:'%d_%d'%((int(n.split('_')[0])+180)//w,(int(n.split('_')[1])+95)//h); tot={}
for n,s in S.items():
    if len(s)<=150000: tot[c(n,10,10)]=tot.get(c(n,10,10),0)+len(s)
for n in sorted(S,key=lambda n:tuple(map(int,n.split('_')))): fn='a'+n if len(S[n])>150000 else 'b'+c(n,10,10) if tot[c(n,10,10)]>90000 else 'c'+c(n,50,40); idx[n]=fn; FL[fn]=FL.get(fn,'')+S[n]+'\n'
no={k:str(i) for i,k in enumerate(FL)}; FL={no[k]:v for k,v in FL.items()}; idx={k:(no[v] if isinstance(v,str) else v) for k,v in idx.items()}
[open(f'{out}/{k}.js','w').write(v) for k,v in FL.items()]; z=sorted(map(len,FL.values())); print(len(FL),'files, largest',z[-5:],'median',z[len(z)//2]); big.sort(reverse=True)
fl=sorted(FL,key=int); fi={f:i for i,f in enumerate(fl)}; cs={k:(fi[v] if isinstance(v,str) else -1-v) for k,v in idx.items() if v!=0}
json.dump(dict(files=fl,cells=cs,names=['Kazakhstan' if n[1]=='Baikonur' else n[1] for n in names]),open('coast_index.json','w'),separators=(',',':'),ensure_ascii=False); print(len(big),'files',sum(b for b,_ in big),big[:12],'median',big[len(big)//2])
