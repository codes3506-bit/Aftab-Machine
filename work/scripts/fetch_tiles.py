import math,os,subprocess,sys
from PIL import Image
z=int(sys.argv[1]); lon0,lat0,lon1,lat1=map(float,sys.argv[2:6]); out=sys.argv[6]
def tile(lon,lat):
    n=2**z; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; return x,y
x0,y0=tile(lon0,lat1); x1,y1=tile(lon1,lat0)
tx0,ty0,tx1,ty1=int(x0),int(y0),int(x1),int(y1)
os.makedirs('tiles',exist_ok=True)
W=(tx1-tx0+1)*256;H=(ty1-ty0+1)*256;img=Image.new('RGB',(W,H))
for tx in range(tx0,tx1+1):
  for ty in range(ty0,ty1+1):
    f=f'tiles/{z}_{tx}_{ty}.jpg'
    if not os.path.exists(f):
      subprocess.run(['curl','-sf','-o',f,f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}'],check=True)
    img.paste(Image.open(f),((tx-tx0)*256,(ty-ty0)*256))
# crop to bbox exactly
cx0=int((x0-tx0)*256);cy0=int((y0-ty0)*256);cx1=int((x1-tx0)*256);cy1=int((y1-ty0)*256)
img=img.crop((cx0,cy0,cx1,cy1));img.save(out,quality=92)
print(out,img.size,'mercator bbox',lon0,lat0,lon1,lat1)
