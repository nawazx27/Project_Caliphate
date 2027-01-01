import odiff as o; from odiff import *
def one(a):
    v=a; n=np.load('n_old.npy'); l=np.load('n_new.npy'); both=n&l; p,q=ra(A[v]['polys']),ra(B[v]['polys']); r=[]
    for s,d in(('was inside, now outside',p&~q&both),('was outside, now inside',q&~p&both),('sea in outline that is land now but outside',l&~n&p&~q)):
        d=nd.binary_opening(d,np.ones((2,2))); lab,k=nd.label(d); 
        if k: u=nd.sum(np.broadcast_to(ca[:,None].astype('f4'),d.shape),lab,range(1,k+1)); i=np.argsort(-u)[:8]; c=nd.maximum_position(lab>0,lab,i+1); r.append((s,round(float(u.sum())),[(round(float(u[j])),round(float(X0+g[1]*S),2),round(float(Y1-g[0]*S),2)) for j,g in zip(i,c)]))
    return v,r
if __name__=='__main__':
    N=[f[2] for f in feats('geo2_v561.json')]; rr=lambda G:rasterize([(g,1) for g in G if not g.is_empty],out_shape=(H,W),transform=from_origin(X0,Y1,S,S),fill=0,dtype='uint8')>0
    np.save('n_old.npy',rr(N+[outline(A['extraLand']['polys'])])); np.save('n_new.npy',rr([f[2] for f in feats(RT+'geo2.json')]))
    with Pool(2) as p:
        for v,r in p.imap(one,('shj','me9','grm','tib','sup')): print(v,*r,sep='\n   ')
