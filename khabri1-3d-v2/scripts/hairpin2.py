import sys,heapq,math,numpy as np,json
sys.path.insert(0,'/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
from smooth import smooth_line,g,resample
from scipy.ndimage import distance_transform_edt
import os
G=1/float(os.environ.get('GR','8')); STEP=8.0; NH=16; MINLEG=int(sys.argv[3]) if len(sys.argv)>3 else 4
CORR=float(sys.argv[1]); CF=float(sys.argv[2])   # corridor half-width, max cut/fill depth
KC=float(sys.argv[6]) if len(sys.argv)>6 else 0.08
HPC=float(sys.argv[5]) if len(sys.argv)>5 else 25
ZG=float(sys.argv[4]) if len(sys.argv)>4 else 133.0
PE,PN=[float(v) for v in en(63.43978,25.42739)]
if os.environ.get('OPT1'):
    import json as _j
    T=[f for f in _j.load(open('/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/output/tracks.geojson'))['features'] if f['properties'].get('name')==os.environ['OPT1']][0]
    C=np.array([c[:2] for c in T['geometry']['coordinates']]); CE,CN=en(C[:,0],C[:,1]); SE,SN=float(CE[0]),float(CN[0]); h0=math.atan2(CN[6]-CN[0],CE[6]-CE[0])
else:
    AE,AN=smooth_line(216,800); SE,SN=AE[-1],AN[-1]; h0=math.atan2(AN[-1]-AN[-4],AE[-1]-AE[-4])
    CE,CN=en(g[790:842,0],g[790:842,1])
GX0,GY0=min(CE.min(),SE)-250,min(CN.min(),SN)-250; GW=int(max(CE.max(),PE)+250-GX0); GH=int(max(CN.max(),PN)+250-GY0)
xx,yy=np.meshgrid(GX0+np.arange(GW),GY0+np.arange(GH)); lo_,la_=ll(xx,yy); ZA=dem(lo_.ravel(),la_.ravel()).reshape(GH,GW); ZA=ZA-10*np.clip((ZA-50)/93.0,0,1)
cE,cN=resample(CE,CN,1.0); m=np.ones((GH,GW),bool); m[np.clip((cN-GY0).astype(int),0,GH-1),np.clip((cE-GX0).astype(int),0,GW-1)]=False
DC=distance_transform_edt(m)
def _ij(E,N): return min(max(int(N-GY0),0),GH-2),min(max(int(E-GX0),0),GW-2)
def Z(E,N):
    i,j=_ij(E,N); fy=N-GY0-i; fx=E-GX0-j
    return float(ZA[i,j]*(1-fx)*(1-fy)+ZA[i,j+1]*fx*(1-fy)+ZA[i+1,j]*(1-fx)*fy+ZA[i+1,j+1]*fx*fy)
def dcorr(E,N): i,j=_ij(E,N); return float(DC[i,j])
z0=Z(SE,SN)
hq=int(round(h0/(2*math.pi/NH)))%NH
key=lambda E,N,h,l,zr:(round(E/3),round(N/3),h,l,round(zr*2))
start=key(SE,SN,hq,MINLEG,z0); data={start:(SE,SN,z0)}; best={start:0.0}; prev={}
pq=[((ZG-z0)/G,0.0,start)]; goal=None; it=0; mz=0
while pq:
    f,c,st=heapq.heappop(pq)
    if c>best.get(st,1e18): continue
    E,N,zr=data[st]; it+=1; mz=max(mz,zr)
    if zr>=ZG-0.01 and math.hypot(E-PE,N-PN)<16: goal=st; break
    if it>3_000_000: break
    h,leg=st[2],st[3]; mv=[]
    for dh in (-1,0,1):
        hh=(h+dh)%NH; a=hh*2*math.pi/NH
        for gg,gc in ((G,0),(G*0.6,3)):
            mv.append((E+STEP*math.cos(a),N+STEP*math.sin(a),hh,min(leg+1,MINLEG),STEP,gg,STEP+2.5*abs(dh)+gc))
    if leg>=MINLEG:
        a=h*2*math.pi/NH
        for side in (1,-1):
            for R in (9.0,12.0,15.0):
                px,py=-math.sin(a)*side,math.cos(a)*side; arc=math.pi*R
                mv.append((E+2*R*px,N+2*R*py,(h+NH//2)%NH,0,arc,G,arc+HPC))
    for E2,N2,hh,lg,L,gg,cost in mv:
        dc=dcorr(E2,N2)
        if dc>CORR: continue
        zr2=min(zr+gg*L,ZG); dz=Z(E2,N2)-zr2
        if abs(dz)>CF: continue
        if lg==0:  # hairpin: the bend apex must also be workable
            ax,ay=(E+E2)/2+ (E2-E)*0, (N+N2)/2
            a=h*2*math.pi/NH; R=L/math.pi; ax+=R*math.cos(a); ay+=R*math.sin(a)
            if abs(Z(ax,ay)-(zr+zr2)/2)>CF*1.3: continue
        k=key(E2,N2,hh,lg,zr2)
        nc=c+cost+KC*dc*L/STEP+0.6*abs(dz)*L/STEP
        if nc<best.get(k,1e18):
            best[k]=nc; prev[k]=st; data[k]=(E2,N2,zr2); heapq.heappush(pq,(nc+(ZG-zr2)/G,nc,k))
print('iters',it,'max zr',mz,'found',goal is not None)
if goal is None: sys.exit(1)
path=[];st=goal
while st is not None: path.append(data[st]+(st[3],)); st=prev.get(st)
path=path[::-1]; P=np.array(path)
hp=[i for i in range(1,len(P)) if P[i,3]==0]
s=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))]
print('nodes',len(P),'hairpins',len(hp),'plan len %.0f'%s[-1],'zr %.1f -> %.1f'%(P[0,2],P[-1,2]))
tz=np.array([Z(e,n) for e,n in P[:,:2]]); print('cut/fill max %.1f min %.1f'%((tz-P[:,2]).max(),(tz-P[:,2]).min()))
json.dump({'pts':P.tolist(),'hp':hp,'post':[PE,PN],'start':[SE,SN]},open(sys.argv[7] if len(sys.argv)>7 else 'out.json','w'))
