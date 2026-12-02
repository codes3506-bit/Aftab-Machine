import sys,json,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
SH=json.load(open('shapes.json'))
def georef(imgfile,z,box):
    m=Mos(z); W_,E_,S_,N_=box; x0,y0=m.px(W_,N_); x1,y1=m.px(E_,S_); ref=np.asarray(m.im.crop((int(x0),int(y0),int(x1),int(y1))).convert('L'))
    img=cv2.imread(imgfile,0); cl=cv2.createCLAHE(3.0,(8,8)); s=cv2.SIFT_create(10000)
    k1,d1=s.detectAndCompute(cl.apply(img),None); k2,d2=s.detectAndCompute(cl.apply(ref),None)
    mt=cv2.BFMatcher().knnMatch(d1,d2,k=2); g=[a for a,b in mt if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in g]); p2=np.float32([k2[a.trainIdx].pt for a in g])
    A,inl=cv2.estimateAffine2D(p1,p2,ransacReprojThreshold=4,maxIters=20000); print(imgfile,'inliers',int(inl.sum()),'/',len(g),'scale',A[0,0])
    def f(px,py):
        X=A[0,0]*px+A[0,1]*py+A[0,2]+int(x0); Y=A[1,0]*px+A[1,1]*py+A[1,2]+int(y0); return m.lonlat(X,Y)
    return f,img.shape
def slide2img(pic,shape):
    bx=next(s for s in SH if s['name']==pic)['box']; h,w=shape
    return lambda X,Y:((X-bx[0])/(bx[2]-bx[0])*w,(Y-bx[1])/(bx[3]-bx[1])*h)
f3,sh3=georef('x/ppt/media/image3.jpg',16,(63.39,63.47,25.38,25.45)); s3=slide2img('Imagery – overview',sh3)
f4,sh4=georef('x/ppt/media/image4.jpg',18,(63.425,63.447,25.420,25.434)); s4=slide2img('Imagery – close-up',sh4)
def conv(name,f,s):
    S=next(x for x in SH if x['name']==name)
    if 'paths' in S: return [[list(f(*s(*p))) for p in P] for P in S['paths']]
    b=S['box']; return list(f(*s((b[0]+b[2])/2,(b[1]+b[3])/2)))
out={}
for n in ['Ov Terrace','Ov Foothills','Ov Climb (3x HP)']: out[n]=conv(n,f3,s3)
for n in ['Ov Ch 1 km','Ov Ch 2 km','Ov Ch 3 km','Ov Ch 4 km','Ov Khabri-1 Post','Ov Ch 0 Shadi K xing']: out[n]=conv(n,f3,s3)
for n in ['Cu Foothills','Cu Climb (3x HP)']: out[n]=conv(n,f4,s4)
for n in ['Cu Ch 3 km','Cu HP1','Cu HP2','Cu HP3','Cu Khabri-1 Post']: out[n]=conv(n,f4,s4)
json.dump(out,open('aln.json','w'))
for k,v in out.items(): print(k, v if not isinstance(v[0],list) else [len(p) for p in v])
