import json,math,numpy as np
def densify(J):
    P=np.array(J['pts']); out=[]; hpinfo=[]
    for i in range(len(P)):
        if i>0 and P[i,3]==0:
            E0,N0,z0=P[i-1,:3];E1,N1,z1=P[i,:3]; c=np.array([(E0+E1)/2,(N0+N1)/2]); R=math.hypot(E1-E0,N1-N0)/2
            hd=math.atan2(P[i-1,1]-P[i-2,1],P[i-1,0]-P[i-2,0]); b0=math.atan2(N0-c[1],E0-c[0])
            fwd=np.array([math.cos(hd),math.sin(hd)])
            # choose sweep direction whose midpoint lies ahead
            sg=max((1,-1),key=lambda s:np.dot([math.cos(b0+s*math.pi/2),math.sin(b0+s*math.pi/2)],fwd))
            for t in np.linspace(0,math.pi,15)[1:]:
                out.append((c[0]+R*math.cos(b0+sg*t),c[1]+R*math.sin(b0+sg*t),z0+(z1-z0)*t/math.pi))
            apex=(c[0]+R*math.cos(b0+sg*math.pi/2),c[1]+R*math.sin(b0+sg*math.pi/2),(z0+z1)/2); hpinfo.append(apex)
        else:
            if i>0:
                for t in np.linspace(0,1,5)[1:-1]: out.append(tuple(P[i-1,:3]*(1-t)+P[i,:3]*t))
            out.append(tuple(P[i,:3]))
    return np.array(out),np.array(hpinfo)
