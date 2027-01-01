import shapely,numpy as np
P=shapely.from_wkb(np.load('noded.npy',allow_pickle=True)); a=shapely.get_coordinates(shapely.get_point(P,0)); b=shapely.get_coordinates(shapely.get_point(P,-1)); k=lambda c:(np.round(c[:,0]/5e-5).astype(np.int64)<<26)+np.round(c[:,1]/5e-5).astype(np.int64)
ka,kb=k(a),k(b); u,ix,n=np.unique(np.r_[ka,kb],return_inverse=True,return_counts=True); m=len(P); deg=np.stack([n[ix[:m]],n[ix[m:]]],1); L=shapely.length(P)*111
d=np.where((deg.min(1)==1)&(L>.8))[0]; d=d[np.argsort(-L[d])]; d=[i for i in d if abs(a[i][0])<171 and abs(a[i][1])<80]; print(len(d)); [print(round(L[i],1),a[i].round(3),b[i].round(3),deg[i]) for i in d[:40]]
