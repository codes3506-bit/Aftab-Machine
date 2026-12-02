import math,os,urllib.request,concurrent.futures as cf
R='/home/user/khabri'; REL=49059
U='https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{r}/{z}/{y}/{x}'
def t(lon,lat,z):
    n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def job(z,W,E_,S,N):
    d=f'{R}/tiles_wb/z{z}'; os.makedirs(d,exist_ok=True); x0,y1=t(W,S,z); x1,y0=t(E_,N,z); bad=[]
    def get(xy):
        x,y=xy; f=f'{d}/{z}_{x}_{y}.jpg'
        if os.path.exists(f) and os.path.getsize(f)>0: return
        for k in range(5):
            try:
                r=urllib.request.urlopen(U.format(r=REL,z=z,y=y,x=x),timeout=30); open(f,'wb').write(r.read()); return
            except Exception as e: err=e
        bad.append(xy)
        import shutil; shutil.copy(f'{R}/tiles/z{z}/{z}_{x}_{y}.jpg',f)
    with cf.ThreadPoolExecutor(16) as ex: list(ex.map(get,[(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)]))
    print(z,'fallback',len(bad),flush=True)
job(16,63.36,63.51,25.35,25.48); job(17,63.395,63.475,25.38,25.45); job(18,63.410,63.460,25.392,25.438)
