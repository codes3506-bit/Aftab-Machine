import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
from scipy.ndimage import gaussian_filter1d
g=np.load('gps.npy')
def resample(E,N,step=5):
    d=np.r_[0,np.cumsum(np.hypot(np.diff(E),np.diff(N)))]; t=np.arange(0,d[-1],step); return np.interp(t,d,E),np.interp(t,d,N)
def smooth_line(i0,i1,sig=4,step=5):
    E,N=en(g[i0:i1+1,0],g[i0:i1+1,1])
    # drop jitter: remove points closer than 3m
    E,N=resample(E,N,1.0); E=gaussian_filter1d(E,sig*5,mode='nearest'); N=gaussian_filter1d(N,sig*5,mode='nearest')
    return resample(E,N,step)
if __name__=='__main__':
    E,N=smooth_line(216,800)
    lo,la=ll(E,N); z=dem(lo,la); s=np.r_[0,np.cumsum(np.hypot(np.diff(E),np.diff(N)))]
    print('len',s[-1])
    # grade over 30 m windows
    for k in range(0,len(s),20):
        k2=min(k+6,len(s)-1); gr=(z[k2]-z[k])/(s[k2]-s[k]+1e-9)
        print('ch %.0f z %.0f grade 1:%.1f'%(s[k],z[k],1/abs(gr) if gr else 999), '^' if gr>0 else 'v')
