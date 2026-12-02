import sys,json,math,numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
from scipy.ndimage import gaussian_filter1d
A=json.load(open('/home/user/khabri/pptx/aln.json'))
segs=[('ter',A['Ov Terrace'][0]),('foot',A['Ov Foothills'][0]),('climb',A['Cu Climb (3x HP)'][0])]
E=[];N=[];T=[]
for t,p in segs:
    p=np.array(p); e,n=en(p[:,0],p[:,1]); 
    if E: e,n=e[1:],n[1:]
    E+=list(e);N+=list(n);T+=[t]*len(e)
E,N=np.array(E),np.array(N)
d=np.r_[0,np.cumsum(np.hypot(np.diff(E),np.diff(N)))]
s=np.arange(0,d[-1],2.0); Ei=np.interp(s,d,E); Ni=np.interp(s,d,N); Ti=[T[min(np.searchsorted(d,x,side='right')-1,len(T)-1)] for x in s]
Ei=gaussian_filter1d(Ei,2,mode='nearest'); Ni=gaussian_filter1d(Ni,2,mode='nearest')
raw=np.r_[0,np.cumsum(np.hypot(np.diff(Ei),np.diff(Ni)))]
def proj(lo,la):
    e,n=en(lo,la); return float(raw[int(np.argmin(np.hypot(Ei-e,Ni-n)))])
mk=[(0.0,0.0)]+[(proj(*A[f'Ov Ch {k} km']),float(k)) for k in (1,2)]+[(proj(*A['Cu Ch 3 km']),3.0),(proj(*A['Cu HP1']),3.15),(proj(*A['Cu HP2']),3.50),(proj(*A['Cu HP3']),3.81),(proj(*A['Ov Ch 4 km']),4.0),(raw[-1],4.28)]
print([(round(a),b) for a,b in mk])
S=np.interp(raw,[a for a,b in mk],[b for a,b in mk])
lo,la=ll(Ei,Ni); z=dem(lo,la); zs=gaussian_filter1d(z,4,mode='nearest')
# RL as per slide: 2 m at Ch 0 -> 153 m at post
zs=gaussian_filter1d(z,50,mode='nearest')
rl=2+(zs-zs[0])*(153-2)/(zs[-1]-zs[0])
i3=int(np.argmin(np.abs(S-3.0))); rl[i3:]=np.interp(S[i3:],[S[i3],S[-1]],[rl[i3],153.0])  # climb: even design grade to the post
rl[:i3+1]=np.maximum.accumulate(np.minimum(rl[:i3+1],rl[i3]))
# section types by slide chainage
typ=['ter' if c<1.2 else ('foot' if c<3.0 else 'climb') for c in S]
json.dump(dict(E=Ei.tolist(),N=Ni.tolist(),S=S.tolist(),rl=rl.tolist(),t=typ,lon=lo.tolist(),lat=la.tolist(),
  marks={k:float(v) for k,v in [('hp1',3.15),('hp2',3.50),('hp3',3.81)]}),open('route.json','w'))
print('raw len',raw[-1],'rl start/end',rl[0],rl[-1],'dem',z[0],z[-1])
for c in (0,1,1.2,2,3,3.15,3.5,3.81,4,4.28): i=int(np.argmin(np.abs(S-c))); print(c,round(rl[i]))
