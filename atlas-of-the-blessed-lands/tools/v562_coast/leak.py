"""inner lines whose ends do not meet anything"""
import pickle,shapely,numpy as np
D=pickle.load(open('inl.pkl','rb')); I=np.array(D['inner'],object); P=shapely.from_wkb(np.load('noded.npy',allow_pickle=True)); k=lambda c:(np.round(c[:,0]/5e-5).astype(np.int64)<<26)+np.round(c[:,1]/5e-5).astype(np.int64)
a,b=(shapely.get_coordinates(shapely.get_point(P,i)) for i in(0,-1)); u,n=np.unique(np.r_[k(a),k(b)],return_counts=True); d1=set(u[n==1].tolist()); e=np.r_[a,b]; e=e[[x in d1 for x in k(e).tolist()]]
T=shapely.STRtree(I); q=T.query(shapely.points(e),predicate='dwithin',distance=1.2e-4); s=np.unique(q[0]); L=np.r_[shapely.length(P),shapely.length(P)]; print(len(s),'loose ends of inner lines'); print(e[s].round(3).tolist()[:40])
