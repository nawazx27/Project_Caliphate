import pickle,glob,numpy as np,collections
S=[];E=[];L=[];R=[];B=[]
for f in glob.glob('cell/*.pkl'):
    for p,l,r in pickle.load(open(f,'rb'))['arcs']: S.append(p[0]);E.append(p[-1]);L.append(l);R.append(r)
S,E,L,R=map(np.array,(S,E,L,R)); k=lambda c:((c[:,0]+(1<<24))<<26)+c[:,1]+(1<<24)
tests={'land':lambda x:x>0,**{'V%d'%(b+1):(lambda x,b=b:(x>>b)&1>0) for b in range(5)},'same label':None}
u,ix=np.unique(np.r_[k(S),k(E)],return_inverse=True); m=len(S); P=np.r_[S,E]; first=np.zeros(len(u),int); first[ix]=np.arange(2*m)
for n,t in tests.items():
    if t is None: continue
    a,b=t(L),t(R); d=a.astype(int)-b.astype(int); w=np.zeros(len(u),int); np.add.at(w,ix[:m],d); np.add.at(w,ix[m:],-d); bad=np.where(w!=0)[0]; c=P[first[bad]]*5e-5; c=c[(np.abs(c[:,1])<84)&(c[:,0]>-169)&(c[:,0]<190)]; print(n,len(c),c[:14].round(2).tolist())
