import json,csv,re,os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=json.load(open(f"{W}/script/script.json"))
L={r['id']:r for r in csv.DictReader(open(f"{W}/02_fact_ledger.csv"))}
wpm=S['wpm']; t=0.0; out=[]; issues=[]; words=0
words_map={"half a million":"504","a fifth":"","two thirds":"64","a third":"34","tenth":"10","twentieth":"20","one month":"1","two":"2","seven":"7","five":"5"}
def fmt(s): return f"{int(s//60)}:{s%60:04.1f}"
out.append(f"# 03 — Script: {S['title']}\n\nTwo-column AV script. Timing at {wpm} wpm plus 0.4 s pause per line (re-timed to real VO in Phase 3). `[F#]` = row in `02_fact_ledger.csv`. No em/en dashes in VO (humanizer rule); numerals kept for captions, expanded for TTS.\n")
for sc in S['scenes']:
    out.append(f"\n## {sc['id']} · {sc['section']}\n\n| Time | VO | On-screen visual |\n|---|---|---|")
    for ln in sc['lines']:
        vo=ln['vo']; n=len(vo.split()); words+=n
        dur= n/wpm*60+0.4 if n else ln.get('hold',4)
        tags=" ".join(f"[{f}]" for f in ln['f'])
        out.append(f"| {fmt(t)}–{fmt(t+dur)} | {vo} {tags} | {ln['vis']} |")
        t+=dur
        # number check
        nums=re.findall(r'\d[\d,]*(?:\.\d+)?',vo)
        for x in nums:
            xs=x.replace(',','')
            if xs in ('2023','2025','2026','2027','2050','2022','1995'): 
                pass
            hay=" ".join((L[f]['claim']+" "+L[f]['value']+" "+L[f]['value_normalised']+" "+L[f]['data_date']).replace(',','') for f in ln['f'] if f in L)
            if xs not in hay and not any(xs in h for h in [hay.replace('.0','')]):
                issues.append((sc['id'],x,vo[:60],ln['f']))
        for f in ln['f']:
            if f not in L: issues.append((sc['id'],'missing tag',f,''))
        if '—' in vo or '–' in vo: issues.append((sc['id'],'dash',vo[:50],''))
out.append(f"\n---\n**Total VO words:** {words} · **Estimated runtime:** {fmt(t)}\n")
open(f"{W}/03_script.md","w").write("\n".join(out))
print("words",words,"runtime",fmt(t))
for i in issues: print("CHECK:",i)
