import sys,json,math,re,numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
import geo as _g
_raw=_g.dem
def dem(lon,lat):
    z=_raw(lon,lat); return z-10*np.clip((z-50)/93.0,0,1)
from smooth import g,resample
from build import densify
from scipy.ndimage import gaussian_filter1d
STEP=5.0
PE,PN=[float(v) for v in en(63.43978,25.42739)]
FL=np.load('flow.npz'); FA=FL['A']
def acc(lon,lat):
    i=((26-np.asarray(lat))*int(FL['H'])).astype(int)-int(FL['r0']); j=((np.asarray(lon)-63)*int(FL['W'])).astype(int)-int(FL['c0'])
    return FA[np.clip(i,0,FA.shape[0]-1),np.clip(j,0,FA.shape[1]-1)]
def smooth_en(E,N,sig_m=20):
    E,N=resample(E,N,1.0); E=gaussian_filter1d(E,sig_m,mode='nearest'); N=gaussian_filter1d(N,sig_m,mode='nearest'); return resample(E,N,STEP)
def road_profile(E,N,maxg=1/8,sig=5):
    lo,la=ll(E,N); z=dem(lo,la); zr=gaussian_filter1d(z,sig,mode='nearest')
    for _ in range(3):
        for k in range(1,len(zr)): zr[k]=min(max(zr[k],zr[k-1]-maxg*STEP),zr[k-1]+maxg*STEP)
        for k in range(len(zr)-2,-1,-1): zr[k]=min(max(zr[k],zr[k+1]-maxg*STEP),zr[k+1]+maxg*STEP)
    return zr
def nearest(E,N,lon,lat):
    e,n=en(lon,lat); return int(np.argmin(np.hypot(E-e,N-n)))
def seg_from(E,N,Z,typ):
    return [dict(E=float(e),N=float(n),z=float(z),t=typ) for e,n,z in zip(E,N,Z)]
# ---------------- OPT 2: CHW (GPS 204-216) + GPS alignment 216-800 + hairpins + pad
E0,N0=en(g[204:801,0],g[204:801,1]); E,N=smooth_en(E0,N0)
k_chw=nearest(E,N,*g[216,:2]); k_div=nearest(E,N,*g[500,:2])
Z=road_profile(E,N)

# join: hairpin path starts at the last smoothed approach point (same start) -> drop duplicate
D,HP=densify(json.load(open('a.json')))
hp_d=np.array(D)
dz0=0.0
# blend the approach tail (last 150 m) onto the hairpin start level
nb=30; Z[-nb:]=Z[-nb:]+(hp_d[0,2]-Z[-1])*np.linspace(0,1,nb)**2
Z=np.minimum(np.maximum(Z,0),999)
pts=seg_from(E[:k_chw+1],N[:k_chw+1],Z[:k_chw+1],'chw')+seg_from(E[k_chw+1:k_div+1],N[k_chw+1:k_div+1],Z[k_chw+1:k_div+1],'exist')+seg_from(E[k_div+1:],N[k_div+1:],Z[k_div+1:],'new')
# re-level hairpin road from the approach end level

pts+=[dict(E=float(e),N=float(n),z=float(min(z,133.0)),t='hp') for k,(e,n,z) in enumerate(hp_d[1:])]
last=pts[-1]; L=math.hypot(PE-last['E'],PN-last['N'])
for t in np.linspace(0,1,max(2,int(L/STEP)))[1:]: pts.append(dict(E=last['E']+(PE-last['E'])*t,N=last['N']+(PN-last['N'])*t,z=133.0,t='pad'))
def finish(pts,name):
    P=np.array([[p['E'],p['N'],p['z']] for p in pts]); ch=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))]
    lo,la=ll(P[:,0],P[:,1]); zt=dem(lo,la)
    for p,c,a,b,t in zip(pts,ch,lo,la,zt): p['ch']=float(c); p['lon']=float(a); p['lat']=float(b); p['zt']=float(t)
    return pts
O2=finish(pts,'opt2')
hp_ch=[]
for k,(e,n,z) in enumerate(HP):
    i=int(np.argmin([math.hypot(p['E']-e,p['N']-n) for p in O2])); hp_ch.append(dict(i=i,ch=O2[i]['ch'],rl=O2[i]['z'],lon=O2[i]['lon'],lat=O2[i]['lat']))
# ---------------- OPT 1: CHW (shared) + existing KMZ (Ch 0.55-4.0) + link to Bend-1 + 1:10 zig-zag (reconstructed) + pad
s=open('/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/k3d/opt1/doc.kml').read()
L1={}
for pm in re.findall(r'<Placemark>(.*?)</Placemark>',s,re.S):
    nm=re.search(r'<name>(.*?)</name>',pm,re.S).group(1);c=re.search(r'<coordinates>(.*?)</coordinates>',pm,re.S).group(1).split()
    L1[nm]=np.array([tuple(map(float,p.split(',')[:2])) for p in c])
ex=L1['Existing tr Ch 0-3.92 km (maint)']; xE,xN=en(ex[:,0],ex[:,1]); xE,xN=smooth_en(xE,xN,6)
Zx=road_profile(xE,xN,1/10)
o1=json.load(open(sys.argv[1])); D1,HP1=densify(o1); D1=np.array(D1)
lE=np.linspace(xE[-1],D1[0,0],12)[1:-1]; lN=np.linspace(xN[-1],D1[0,1],12)[1:-1]; lZ=np.linspace(Zx[-1],D1[0,2],12)[1:-1]
p1=seg_from(E[:k_chw+1],N[:k_chw+1],Z[:k_chw+1],'chw')+seg_from(xE,xN,Zx,'exist')+seg_from(lE,lN,lZ,'new1')+seg_from(D1[:,0],D1[:,1],D1[:,2],'new1')
last=p1[-1]; L=math.hypot(PE-last['E'],PN-last['N'])
for t in np.linspace(0,1,max(2,int(L/STEP)))[1:]: p1.append(dict(E=last['E']+(PE-last['E'])*t,N=last['N']+(PN-last['N'])*t,z=131.2,t='pad'))
O1=finish(p1,'opt1')
hp1=[]
for k,(e,n,z) in enumerate(HP1):
    i=int(np.argmin([math.hypot(p['E']-e,p['N']-n) for p in O1])); hp1.append(dict(i=i,ch=O1[i]['ch'],rl=O1[i]['z'],lon=O1[i]['lon'],lat=O1[i]['lat']))
# ---------------- quantities (assessed from GLO-30 DEM) for Opt 2
W=4.27; out={}
def quant(P,types):
    idx=[k for k,p in enumerate(P) if p['t'] in types]
    if not idx: return 0.0,0.0,0.0
    n=len(P); cut=fill=rock=0.0
    Ee=np.array([p['E'] for p in P]); Nn=np.array([p['N'] for p in P]); Cc=np.array([p['ch'] for p in P])
    I=np.array(idx); J=np.minimum(I+1,n-1); K=np.maximum(I-1,0)
    tx=Ee[J]-Ee[K]; ty=Nn[J]-Nn[K]; nn=np.hypot(tx,ty); nn[nn==0]=1; tx/=nn; ty/=nn
    zl=dem(*ll(Ee[I]+ty*8,Nn[I]-tx*8)); zr=dem(*ll(Ee[I]-ty*8,Nn[I]+tx*8)); cs=np.abs(zr-zl)/16
    d=np.array([P[k]['zt']-P[k]['z'] for k in I]); side=W*W*cs/8
    ac=side+np.where(d>0,W*d+d*d,0); af=side+np.where(d<0,-W*d+1.5*d*d,0)
    ds=(Cc[J]-Cc[K])/np.maximum(1,J-K)
    rk=np.array([P[k]['t'] in ('hp','pad') and P[k]['z']>=100 for k in I])
    return float((ac*ds).sum()),float((af*ds).sum()),float((ac*ds*0.6*rk).sum())
def length(P,types): return sum(P[k+1]['ch']-P[k]['ch'] for k in range(len(P)-1) if P[k+1]['t'] in types)
q={}
for key,types in (('chw',('chw',)),('exist',('exist',)),('new',('new',)),('hp',('hp',)),('pad',('pad',))):
    c,f,r=quant(O2,types); q[key]=dict(len=length(O2,types),cut=c,fill=f,rock=r)
q['hp']['cut']+=150*len(HP); q['hp']['fill']+=60*len(HP); q['hp']['rock']+=0.6*150*len(HP)
# pad 40'x40' (12.2 m sq) at RL 133: cut to formation
padA=12.2*12.2; zpad=float(np.max([p['zt'] for p in O2 if p['t']=='pad'] or [133])); padcut=padA*max(0,zpad-133.0)*0.5
q['pad']['cut']+=padcut; q['pad']['rock']+=padcut*0.8
# nullah crossings on the approach (catchment > 3 ha), merged within 60 m
xs=[]
for p in O2:
    if p['t'] in ('exist','new'):
        a=float(acc(p['lon'],p['lat']))
        if a>3 and (not xs or p['ch']-xs[-1]['ch']>60): xs.append(dict(ch=p['ch'],ha=a,t=p['t'],lon=p['lon'],lat=p['lat']))
        elif a>3 and a>xs[-1]['ha']: xs[-1].update(ha=a,ch=p['ch'],lon=p['lon'],lat=p['lat'])
json.dump(dict(opt2=O2,opt1=O1,hp2=hp_ch,hp1=hp1,q2=q,xings=xs,post=dict(E=PE,N=PN)),open('routes.json','w'))
print('OPT2 total %.2f km'%(O2[-1]['ch']/1000)); 
for k,v in q.items(): print(k,{a:round(b) for a,b in v.items()})
print('chainages: chw end %.2f, div %.2f, take-off %.2f, end %.2f'%(O2[k_chw]['ch']/1000,O2[k_div]['ch']/1000,[p for p in O2 if p['t']=='hp'][0]['ch']/1000,O2[-1]['ch']/1000))
print('hairpins',[(round(h['ch']/1000,2),round(h['rl'])) for h in hp_ch])
print('xings',[(round(x['ch']/1000,2),round(x['ha']),x['t']) for x in xs])
print('OPT1 total %.2f km'%(O1[-1]['ch']/1000),'zz start ch %.2f'%([p for p in O1 if p['t']=='new1'][0]['ch']/1000),'hp1',[(round(h['ch']/1000,2),round(h['rl'])) for h in hp1])
# grade check on hairpin section
hp=[p for p in O2 if p['t']=='hp']; gr=[(hp[k+1]['z']-hp[k]['z'])/max(1e-6,hp[k+1]['ch']-hp[k]['ch']) for k in range(len(hp)-1)]
print('hp grade max 1:%.2f  overall 1:%.2f'%(1/max(gr),(hp[-1]['ch']-hp[0]['ch'])/(hp[-1]['z']-hp[0]['z'])))
ap=[p for p in O2 if p['t'] in('exist','new')]; ga=[abs(ap[k+1]['z']-ap[k]['z'])/STEP for k in range(len(ap)-1)]; print('approach steepest 1:%.1f'%(1/max(ga)))
