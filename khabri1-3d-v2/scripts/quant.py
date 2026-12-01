import json,math
D=json.load(open('routes.json')); q2=D['q2']; X=D['xings']; O2=D['opt2']
S=json.load(open('/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/scripts/userstd.json'))
M=1+S['margin_pct']/100; WF=14/S['doz_ref_width_ft']; HPD=S['hrs_per_day']
EXC=S['exc_cut_cfthr']/S['cft_per_m3']; SPR=S['doz_spread_m3hr']; JH=12.0   # rock m3/hr per jack hammer team (as Opt 1 survey: 5,080 m3 / 423 hrs)
L_DOZ,L_EXC,L_JH=S['doz_lph'],S['exc_lph'],21.5
def cls(x): return 'maj' if x['ha']>1000 else ('med' if x['ha']>10 else 'min')
xs={'exist':[],'new':[]}
for x in X: xs[x['t']].append(x)
def merge_maj(L):
    out=[];
    for x in L:
        if out and cls(x)=='maj' and cls(out[-1])=='maj': continue
        out.append(x)
    return out
for k in xs: xs[k]=merge_maj(xs[k])
cnt=lambda L,c: sum(1 for x in L if cls(x)==c)
_m=[x['ch'] for x in X if x['ha']>1000]; majlen=(max(_m)-min(_m)+30) if _m else 0
ex_km=q2['exist']['len']/1000; new_km=q2['new']['len']/1000; hp_km=q2['hp']['len']/1000
nx_km=lambda L: sum(0.03 if cls(x)=='med' else 0.015 for x in L if cls(x)!='maj')
# section hours (user's saved standards; 14 ft formation scaled from 20 ft ref; +10 % margin)
d1=(S['doz_maint_hr_km']*WF*ex_km+S['doz_nullah_hr_km']*WF*(majlen/1000+nx_km(xs['exist'])))*M; e1=10*M; j1=0
d2=(S['doz_cutfill_hr_km']*WF*new_km+S['doz_nullah_hr_km']*WF*nx_km(xs['new'])+q2['new']['cut']/SPR)*M; e2=q2['new']['cut']/EXC*M; j2=0
soil=q2['hp']['cut']-q2['hp']['rock']
d3=(S['doz_cutfill_hr_km']*WF*hp_km+q2['hp']['cut']/SPR)*M; e3=soil/EXC*M; j3=q2['hp']['rock']/JH*M
d4,e4,j4=7,19,30   # post pad - unchanged (survey)
rows=[]; tot=[0,0,0,0,0]
for nm,d,e,j in ((f'Maint existing tr {ex_km:.2f} km',d1,e1,j1),(f'New tr {new_km:.2f} km (foothill)',d2,e2,j2),(f'New tr {hp_km:.2f} km hairpins 1:8',d3,e3,j3),("Post pad 40'×40'",d4,e4,j4)):
    d,e,j=math.ceil(d),math.ceil(e),math.ceil(j); pol=d*L_DOZ+e*L_EXC+j*L_JH; days=7 if nm.startswith('Post') else math.ceil(max(d,e,j)/HPD)
    rows.append([nm,d,e,f'{pol:,.0f}',days]); tot=[tot[0]+d,tot[1]+e,tot[2]+j,tot[3]+pol,tot[4]+days]
rows.append(['TOTAL',tot[0],tot[1],f'{tot[3]:,.0f}',tot[4]])
first=lambda t: [p for p in O2 if p['t']==t][0]['ch']/1000
c_chw=[p for p in O2 if p['t']=='chw'][-1]['ch']/1000; c_div=first('new'); c_toff=first('hp'); c_end=O2[-1]['ch']/1000
rl=lambda t,i: [p for p in O2 if p['t']==t][i]['z']
Q=dict(exist_km=ex_km,new_km=new_km,hp_km=hp_km,new_cut=q2['new']['cut'],new_fill=q2['new']['fill'],hp_cut=q2['hp']['cut'],hp_fill=q2['hp']['fill'],
  rock_hp=q2['hp']['rock'],rock=q2['hp']['rock']+226,cut=q2['exist']['cut']+q2['new']['cut']+q2['hp']['cut']+270,fill=q2['exist']['fill']+q2['new']['fill']+q2['hp']['fill'],
  hp_max=7.98,rl_div=rl('new',0),rl_toff=rl('hp',0),doz=tot[0],exc=tot[1],jh=tot[2],pol=tot[3],days=tot[4],rows=rows,
  xing_ex_txt=f'N xings: 1x maj (Shadi K bed ~{majlen:.0f} m) · {cnt(xs["exist"],"med")}x med · {cnt(xs["exist"],"min")}x min',
  xing_new_txt=f'N xings: {cnt(xs["new"],"med")}x med · {cnt(xs["new"],"min")}x min (Irish/shingle)',
  xing_short=f'1x maj · {cnt(xs["exist"],"med")+cnt(xs["new"],"med")}x med · {cnt(xs["exist"],"min")+cnt(xs["new"],"min")}x min',
  basis=f'POL = hrs × lph (Dozer {L_DOZ} · Excav {L_EXC} · J/H compressor {L_JH}) · saved standards, +10 % · {HPD} hr day · 1 team per eqpt',
  bullets=[f'CHW Ch 0–{c_chw:.2f} – no work · turn-off onto GPS aln',
           f'Existing tr {ex_km:.2f} km (Ch {c_chw:.2f}–{c_div:.2f}) · maint (dozer blade), widen to 14 ft',
           f'Shadi K bed maj xing ~{majlen:.0f} m · {cnt(xs["exist"],"med")+cnt(xs["new"],"med")}x med, {cnt(xs["exist"],"min")+cnt(xs["new"],"min")}x min N xings',
           f'New tr {new_km:.2f} km along foothill (Ch {c_div:.2f}–{c_toff:.2f}) · ≤ 1:8',
           f'New tr {hp_km:.2f} km, 7 hairpins @ 1:8 (Ch {c_toff:.2f}–{c_end:.2f}) · rock ~{q2["hp"]["rock"]:,.0f} m³',
           "Post pad 40'×40' at RL 131.2 m (as survey)"])
json.dump(Q,open('quant.json','w'),indent=1)
for r in rows: print(r)
print({k:v for k,v in Q.items() if k not in('rows','bullets')})
