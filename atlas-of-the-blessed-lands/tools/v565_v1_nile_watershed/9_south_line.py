"""The southern line: from Lake Tanganyika up the Malagarasi, then by the high ground between the rivers (cheapest path: every river crossed costs its size) to the Indian Ocean opposite Zanzibar."""
import numpy as np,pickle,sys
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
U=np.load('u2.npy'); A=np.load('dem2.npy'); k=4; H,W=[q//k for q in U.shape]; u=U[:H*k,:W*k].reshape(H,k,W,k).max((1,3)); a=np.nanmean(A[:H*k,:W*k].reshape(H,k,W,k),(1,3)); s=600/k; X0,Y1=29,-1
yy,xx=np.mgrid[0:H,0:W]; lon=X0+(xx+.5)/s; lat=Y1-(yy+.5)/s
c=1+np.minimum(60,(u/6)**.6)
big=(u>90000)&(u<160000)&(lon>29.7)&(lon<31.2)&(lat>-5.6)&(lat<-4.9)&(a>772); c[big]=.5   # the lower Malagarasi itself is the line
c[(a<1)]=200; i=np.arange(H*W).reshape(H,W); R=[];C=[];V=[]
for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
    a0=i[:H-dy,max(0,-dx):W-max(0,dx)]; b0=i[dy:,max(0,dx):W+min(0,dx)]; w=(c.flat[a0.ravel()]+c.flat[b0.ravel()])/2*np.hypot(dx,dy); R.append(a0.ravel());C.append(b0.ravel());V.append(w)
G=coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(H*W,H*W)).tocsr()
n=lambda x,y:int((Y1-y)*s)*W+int((x-X0)*s)
def path(p,q):
    d,pr=dijkstra(G,directed=False,indices=n(*p),return_predecessors=True); o=[n(*q)]
    while o[-1]!=n(*p): o.append(pr[o[-1]])
    o=np.array(o[::-1]); return np.column_stack([lon.flat[o],lat.flat[o]]),u.flat[o]
via=[(29.80,-5.22),(38.80,-6.06)]; L,uu=path(*via); print('crosses rivers bigger than 1500 km2 at',sorted({(round(float(x),1),round(float(y),1),int(z)//1000) for (x,y),z in zip(L,uu) if z>1500 and x>31.1})); print(L[::60].round(2).tolist(),'u at coast end',uu[-3:])
pickle.dump(L,open('south.pkl','wb'))
