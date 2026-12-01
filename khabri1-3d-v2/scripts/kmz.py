import json,zipfile
D=json.load(open('routes.json')); O2=D['opt2']; O1=D['opt1']
def coords(P): return ' '.join(f"{p['lon']:.7f},{p['lat']:.7f},{p['z']:.1f}" for p in P)
sty={'chw':'ff2823e1','exist':'fff8e896','new':'fff5d600','hp':'fff5d600','pad':'fff5d600'}
names={'chw':'CHW Ch 0-{b:.2f} km (no work)','exist':'Opt 2 existing tr Ch {a:.2f}-{b:.2f} km (maint, GPS aln)','new':'Opt 2 new tr Ch {a:.2f}-{b:.2f} km along foothill (<=1:8)','hp':'Opt 2 hairpins Ch {a:.2f}-{b:.2f} km @ 1:8 (7 HPs)','pad':'Opt 2 to post pad'}
pm=[]
for t in ['chw','exist','new','hp','pad']:
    P=[p for p in O2 if p['t']==t]
    if not P: continue
    a,b=P[0]['ch']/1000,P[-1]['ch']/1000
    pm.append(f"<Placemark><name>{names[t].format(a=a,b=b)}</name><Style><LineStyle><color>{sty[t]}</color><width>4</width></LineStyle></Style><LineString><tessellate>1</tessellate><coordinates>{coords(P)}</coordinates></LineString></Placemark>")
for k,h in enumerate(D['hp2']):
    pm.append(f"<Placemark><name>HP-{k+1} RL {h['rl']:.0f} (Ch {h['ch']/1000:.2f})</name><Point><coordinates>{h['lon']:.7f},{h['lat']:.7f},0</coordinates></Point></Placemark>")
pm.append("<Placemark><name>Khabri-1 post RL 133</name><Point><coordinates>63.43978,25.42739,0</coordinates></Point></Placemark>")
kml=f'<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Khabri-1 Opt 2 - GPS aln with 1:8 hairpins</name><description>Opt 2 alignment from GPS track 30 Nov-1 Dec 2026 (smoothed); hairpin climb designed at 1:8 on Copernicus GLO-30 (summit corrected to survey RL 133). Assessed - confirm on ground.</description>{"".join(pm)}</Document></kml>'
with zipfile.ZipFile('Khabri1_Opt2_GPS_Hairpins_1in8.kmz','w',zipfile.ZIP_DEFLATED) as z: z.writestr('doc.kml',kml)
print('ok')
