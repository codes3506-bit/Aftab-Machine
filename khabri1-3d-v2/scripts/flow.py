import sys,numpy as np,tifffile,heapq
D=tifffile.imread('/home/user/khabri/tiles/cop_N25E063.tif').astype(np.float64); H,W=D.shape
# window around site
r0,r1=int((26-25.48)*H),int((26-25.36)*H); c0,c1=int((63.36-63)*W),int((63.51-63)*W)
Z=D[r0:r1,c0:c1].copy(); h,w=Z.shape
# priority-flood fill
F=Z.copy(); done=np.zeros_like(Z,bool); pq=[]
for i in range(h):
    for j in (0,w-1): heapq.heappush(pq,(F[i,j],i,j)); done[i,j]=True
for j in range(w):
    for i in (0,h-1):
        if not done[i,j]: heapq.heappush(pq,(F[i,j],i,j)); done[i,j]=True
nb=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
while pq:
    z,i,j=heapq.heappop(pq)
    for di,dj in nb:
        a,b=i+di,j+dj
        if 0<=a<h and 0<=b<w and not done[a,b]:
            done[a,b]=True; F[a,b]=max(F[a,b],z+1e-3); heapq.heappush(pq,(F[a,b],a,b))
# D8 accumulation
order=np.argsort(-F,axis=None); acc=np.ones(h*w)
Ff=F.ravel()
for k in order:
    i,j=divmod(k,w); best=None; bd=0
    for di,dj in nb:
        a,b=i+di,j+dj
        if 0<=a<h and 0<=b<w:
            d=(F[i,j]-F[a,b])/(1.414 if di and dj else 1)
            if d>bd: bd=d; best=a*w+b
    if best is not None: acc[best]+=acc[k]
A=acc.reshape(h,w)*0.0729   # ha per 27m cell approx
np.savez('flow.npz',A=A,r0=r0,c0=c0,H=H,W=W)
print(A.max())
