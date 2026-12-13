"""Builds work/02_fact_ledger.csv from a curated list of deck claims.
Normalisation factors: Engineer Handbook Ch18 (1 AF = 43,560 cu ft; cu ft->m3 0.02832; imp gal 4.5461 L; US gal 3.7853 L)."""
import csv, json, sys, os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slides=json.load(open(f"{W}/01_extract/slides.json"))
hidden={s['slide']:s['hidden'] for s in slides}
AF=43560*0.0283168   # m3
IG=4.5461; UG=3.7853
def norm(v,u):
    try: x=float(str(v).replace(',',''))
    except: return "",""
    if u=="AF": return f"{x*AF/1e6:.3f}","million m3"
    if u=="MGD": return f"{x*IG*1000:,.0f} (US: {x*UG*1000:,.0f})","m3/day (imp gal; US gal in brackets)"
    if u=="MG": return f"{x*IG*1000:,.0f} (US: {x*UG*1000:,.0f})","m3 (imp; US)"
    if u=="gal/person/day": return f"{x*IG:.0f} (US: {x*UG:.0f})","L/person/day (imp; US)"
    if u=="gallon": return f"{x*IG:,.0f} (US: {x*UG:,.0f})","litres"
    if u=="km": return f"{x:g}","km"
    return "",""
# id, slide, category, claim, value, unit, data_date, source_as_given, flag
R=[
# --- Framing / timeline
("Timeline",16,"Crisis brief Sep 2025: total supply to Gwadar city, Jiwani & surroundings","1.87","MGD","Sep 2025","Gwd Water Mgmt brief Sep 25",""),
("Timeline",16,"Sep 2025: Akra, Sawad and Belar dams dry","dry","","Sep 2025","Deck timeline",""),
("Timeline",17,"Oct 2025 emergency: Mirani tankers + bowsers supply","1.42","MGD","Oct 2025","Deck","Slide 16/17 timeline says ~1.4 MGD; slides 28/49 say tankers ~1.1 MGD"),
("Timeline",17,"Oct 2025 total supply (emergency)","3.77","MGD","Oct 2025","Deck",""),
("Timeline",16,"Feb 2026: SKD–Gwadar line restored; tanker reliance ended","Feb 2026","","Feb 2026","Daily Independent 13/16 Feb 26",""),
("Timeline",18,"Nov 2026 total supply (piped + plant)","4.61","MGD","Nov 2026","Deck","Slide 16 timeline labels same event Oct 26; slide 18 says Nov 26. 4.61 is a peak/upper value; monthly average Oct 26 = 4.50 (slide 12); Dec 26 avg = 2.95"),
("Supply",19,"Total supply Dec 2026 by source (excl Sunstar wells)","3.41","MGD","Dec 2026","Deck table","Table says total 3.41 'excl Sunstar wells' but 2.2+0.8+0.40=3.40; with wells 3.70"),
("Supply",20,"Total supply Dec 2026 (average)","3.52","MGD","Dec 2026","Deck","3.52 is Oct25–Dec26 average of Gwd City supply (slide 12), not Dec 26 value (2.95)"),
("Supply",12,"Monthly average supply Oct 2025","2.63","MGD","Oct 2025","Deck table",""),
("Supply",12,"Monthly average supply peak Oct 2026","4.50","MGD","Oct 2026","Deck table",""),
("Supply",12,"Monthly average supply Dec 2026 (Sawad under maint, SKD only)","2.95","MGD","Dec 2026","Deck table","Conflicts with slide 8 '3.52–4.61 MGD' for Oct–Dec 26 and slide 19 '3.41'"),
("Supply",12,"Average supply Oct 2025–Dec 2026","3.52","MGD","2025-26","Deck table",""),
# demand
("Demand",8,"Gwadar city demand Dec 2026","4.0","MGD","Dec 2026","Deck",""),
("Demand",8,"Gwadar city shortfall Dec 2026","~0.5","MGD","Dec 2026","Deck","Based on 3.52 avg; using Dec 26 actual 2.95 the shortfall is ~1.05"),
("Demand",20,"Conservative demand per person (domestic)","13","gal/person/day","2025","Deck: 'as per WHO guidelines, min for basic needs'","Gallon type unstated. WHO basic-access ~20 L/p/d; 13 imp gal = 59 L. Attribution to WHO needs checking"),
("Demand",20,"Ideal demand per person (domestic)","40","gal/person/day","2025","Deck: 'WHO' (slide 20) / 'considered ideal' (slide 34)","40 imp gal = 182 L. Not a WHO figure as far as known – check"),
("Demand",20,"Conservative demand (Gwd, Jiwani, Sunstar) 2025","3.51","MGD","2025","Deck",""),
("Demand",20,"Ideal demand 2025","9.2","MGD","2025","Deck",""),
("Demand",20,"Ideal demand Dec 2026","9.8","MGD","Dec 2026","Deck","Remarks column says '2025 baseline' for this 2026 figure"),
("Demand",20,"Ideal shortfall Sep 2025","7.33","MGD","Sep 2025","Deck","= 79.6% of 9.2"),
("Demand",20,"Ideal demand–supply gap Sep 2025","79.6","%","Sep 2025","Deck",""),
("Demand",20,"Ideal shortfall Dec 2026","6.28","MGD","Dec 2026","Deck","9.8−3.52=6.28 (64%)"),
("Demand",20,"Ideal gap Dec 2026","64","%","Dec 2026","Deck","Slide 18 shows 49.9% gap (4.59 MGD) vs 9.2 demand for Nov 26 – different supply & demand basis"),
("Demand",20,"Conservative shortfall Dec 2026","0.48","MGD","Dec 2026","Deck",""),
("Demand",20,"Gap reduced by 37%","37","%","Dec 2026","Deck","(7.33−6.28)/7.33 = 14%, not 37%. 37% doesn't reproduce – FLAG"),
("Demand",73,"Demand 2030 conservative / ideal","4.22 / 11.07","MGD","2030","Deck (hidden, Sep 25 brief)",""),
("Demand",73,"Demand 2035 conservative / ideal","5.59 / 14.64","MGD","2035","Deck (hidden)",""),
("Demand",22,"Tehsil-wise total demand (Gwd 4.0, Pasni 2.0, Ormara 0.8, Jiwani 1.6)","8.4","MGD","Oct 2026","Gwd Water Mgmt update brief 25 Oct 26","Notes: 'Cfm for this slide otherwise hide it'. Jiwani 1.6 conflicts with conservative calc 0.94 (slide 40)"),
# population
("Population",29,"Gwadar district population 2023 census","305,160","persons","2023","Census 2023 (as used)",""),
("Population",29,"District population 2026 projection (1.86%)","316,726","persons","2026","Deck calc",""),
("Population",29,"District population 2050 (baseline 1.86% / high 3.7%)","504,232 / 828,681","persons","2050","Deck calc","Formula P=P0·e^(kt) with k=1.86% gives 2050 ≈ 504k – consistent"),
("Population",30,"Gwadar tehsil population 2023","147,673","persons","2023","Census 2023 (as used)","Slide 30 2026+ values printed as '153.270' (decimal point instead of thousands separator)"),
("Population",30,"Pasni tehsil population 2023","74,128","persons","2023","Census",""),
("Population",31,"Jiwani tehsil population 2023","35,004","persons","2023","Census",""),
("Population",31,"Ormara tehsil population 2023","27,832","persons","2023","Census",""),
("Population",32,"Sunstar (Suntsar) sub-tehsil population 2023","20,523","persons","2023","Census",""),
("Allocation",33,"Allocation framework: domestic 50, industrial 20, commercial 15, environment 5, losses 10","50/20/15/5/10","%","","'World Bank & UN guidelines for developing arid coastal cities'","Source attribution unverified"),
# dams aggregate
("Dams",7,"Dams in area of responsibility","12 (9 large, 3 small)","count","Dec 2026","Deck","Slide 78 says 9 dams influence WS (7 large, 2 small). 13 dams appear on slide 6 map"),
("Dams",7,"Existing storage capacity (all dams)","187,299","AF","Dec 2026","Deck","Sum of listed caps excl Mirani (incl Mirani = 489,299). Check basis"),
("Dams",7,"Water available Dec 2026","62,765","AF","Dec 2026","Deck","Sum of slide 7 avail excl Mirani = 53,065; incl Shadi Kaur 14,500 not 12,500 = 55,065. Doesn't reproduce – FLAG"),
("Dams",7,"Water available as % of capacity","34","%","Dec 2026","Deck",""),
("Dams",7,"Under-construction storage (Shehzanik + Surkaur)","66,850","AF","Dec 2026","Deck","66,000+850=66,850 ok; slide 11 says 66,320; slide 45 says 67,000"),
# Mirani
("Mirani",6,"Mirani Dam capacity","302,000","AF","Dec 2026","Irr Dept GoB / PCRWR",""),
("Mirani",6,"Mirani Dam water available","150,000","AF","Dec 2026","Irr Dept","50% full"),
("Mirani",52,"Mirani completed 2006 under WAPDA; cost Rs 6.2 bn","2006","year","","Deck",""),
("Mirani",52,"Mirani command area Kech Valley","33,200","acres","","Deck",""),
("Mirani",6,"Mirani not connected to Gwadar – tankers only","not connected","","Dec 2026","Deck",""),
("Mirani",21,"Mirani pipeline capacity","7.0","MGD","","Way Fwd 2025","Slide 104 counts Mirani as 6.0 MGD"),
("Mirani",49,"Mirani pipeline approvals: PDWP 3 Jul 26 → CDWP Aug 26 → ECNEC 10 Oct 26","10 Oct 2026","date","Oct 2026","Bal P&D Jul 26; Minute Mirror 31 Aug 26; Pakera 10 Oct 26",""),
("Mirani",21,"Mirani pipeline approved cost","23.82","Rs bn","Oct 2026","Deck slides 21, 52","Slides 26, 28, 49 say Rs 29 bn. Sep 25 PC-I Rs 26.69 bn (201 km) – CONTRADICTION"),
("Mirani",49,"Mirani pipeline approved length","125","km","Oct 2026","Deck","Sep 25 PC-I 201 km (slide 111: 201.35 km)"),
("Mirani",28,"Tanker water cost (2026)","~5","Rs/gal","2026","Deck",""),
("Mirani",49,"Phase-1 tankers from Mirani Oct 2025","~1.1","MGD","Oct 2025","Deck","See tanker 1.42 conflict"),
# Shadi Kaur
("Shadi Kaur",6,"Shadi Kaur Dam capacity","37,000","AF","Dec 2026","Deck slide 6 note: re-confirmed 37,000","Speaker notes slides 6 & 9 say 35,000 per CE Irr Dept (Express Tribune 17 Mar 23) – CONTRADICTION within deck"),
("Shadi Kaur",6,"Shadi Kaur water available (10 Dec 26)","12,500","AF","10 Dec 2026","Irr Dept / PCRWR","Slide 9 & 48/50 say 14,500 AF; slide 7 says 50% full but 12,500/37,000=34%; slide 50 says 20%"),
("Shadi Kaur",9,"Shadi Kaur draw (Gwd city + Pasni incl agri)","2.2","MGD","Dec 2026","Deck",""),
("Shadi Kaur",9,"Shadi Kaur endurance","2.5–3 months (to ~Feb–Mar 2027)","","Dec 2026","Deck","Check: 12,500 AF = 15.4 Mm3; at 2.2 MGD (10,000 m3/d imp) ≈ 1,540 days excluding losses/dead storage. Endurance figure must reflect dead storage/evaporation – not reproducible from deck"),
("Shadi Kaur",9,"Shadi Kaur inaugurated 2016 near Pasni","2016","year","","Deck",""),
("Shadi Kaur",9,"Shadi Kaur cost Rs 7.93 bn (original Rs 2.637 bn, thrice-revised PC-1)","7.93","Rs bn","","Business Recorder (per notes)",""),
("Shadi Kaur",48,"SKD–Gwadar line rehabilitated (idle 3+ years)","~150","km","Feb 2026","Deck",""),
# Sawad
("Sawad",6,"Sawad Dam capacity","45,000","AF","Dec 2026","Deck","Notes say 46,000 per CE Irr Dept; slide 45 & 78 say 47,000"),
("Sawad",6,"Sawad water available (10 Dec 26)","200","AF","10 Dec 2026","Irr Dept","Slide 10: 700 AF; slide 47/48: 800 AF; slide 7: '200/45,000 (3%)' but 200/45,000=0.4%"),
("Sawad",6,"Sawad draw to Gwadar city via Chawad Dagar","0.9","MGD","Dec 2026","Deck",""),
("Sawad",6,"Sawad expected to stop supplying Gwadar","~20 Dec 2026","date","Dec 2026","Deck","Endurance stated 5–8 days (slide 6) vs 12–14 days (slide 10)"),
("Sawad",10,"Sawad built 2017; cost Rs 2 bn","2017","year","","Deck",""),
("Sawad",10,"Sawad shortfall cause: no rain for two seasons","two seasons","","Dec 2026","Irr Dept (per deck)",""),
# Akra
("Akra",6,"Akra Dam capacity (silted)","6,000","AF","Dec 2026","Deck","Original 10,000? slides vary: 6,000 / 6,500 / 7,000 / 8,000 AF"),
("Akra",6,"Akra water available","500","AF","10 Dec 2026","Irr Dept","Slide 46: 650 AF; slide 7 says 20% but 500/6,000=8%"),
("Akra",19,"Akra supply to Jiwani & 7 villages","0.69–0.8","MGD","Dec 2026","Deck","0.69 (slides 8,18,46) vs 0.8 (slides 6,19)"),
("Akra",90,"Akra built 1995; silting reduced capacity","1995","year","","Deck",""),
("Akra",8,"Akra supply to Gwadar city ceased","19 Jun 2025","date","","Deck",""),
# Shehzanik
("Shehzanik",11,"Shehzanik Dam capacity (new PC-1)","66,320","AF","Dec 2026","Deck","66,000 (slides 6,53) / 67,000 (slide 45); original 57,000"),
("Shehzanik",11,"Shehzanik cost revised Rs 2.63 bn → Rs 7.29 bn","7.29","Rs bn","Dec 2026","Deck","Slide 89: Rs 7.5 bn"),
("Shehzanik",11,"Shehzanik funds released","2.28","Rs bn","Dec 2026","Deck","Slide 45: 2.04; slide 89: 1.75; slide 53 PSDP total Rs 2.23 bn"),
("Shehzanik",11,"Shehzanik physical progress (new PC-1)","40","%","Dec 2026","Deck","Notes say reconcile with 35%; old PC-1 58%"),
("Shehzanik",45,"Shehzanik construction started 2022, original completion target Jun 2025","2022","year","","Deck",""),
("Shehzanik",45,"Shehzanik delays: no geotech investigation; 2022 floods spillway redesign; security; funds","","","","Deck",""),
# Other dams
("Other dams",6,"Basol Dam cap / available","47,000 / 31,500","AF","Dec 2026","Irr Dept","Slide 13: cap 37,000"),
("Other dams",59,"Basol supplies Ormara & 7 villages","0.5","MGD","Oct 2026","Deck",""),
("Other dams",6,"Dosi Dam cap / available (not connected)","16,000 / 5,990","AF","Dec 2026","Irr Dept",""),
("Other dams",6,"Shinzani Dam cap / available (not connected)","17,800 / 1,000","AF","Dec 2026","Irr Dept","Slide 96: cap 16,000"),
("Other dams",6,"Belar Dam cap / available","10,588 / 1,100","AF","Dec 2026","Irr Dept",""),
("Other dams",6,"Kanero Dam cap / available","930 / 100","AF","Dec 2026","Irr Dept",""),
("Other dams",6,"Makola Dam cap / available","396 / 150","AF","Dec 2026","Irr Dept",""),
("Other dams",6,"Rumro Dam cap / available (crack, needs major upgrade)","6,585 / 25","AF","Dec 2026","Irr Dept",""),
("Other dams",6,"Surkaur Dam cap; 40% built","850","AF","Dec 2026","Irr Dept","Slide 13: 65.5% complete; slide 91: 38%"),
("Other dams",54,"Surkaur construction stopped by locals over water-diversion fears","","","","Deck (addressed by DC Gwadar)",""),
("Pipelines",78,"Pipeline already laid / under construction / PC-I forwarded","275 / 42 / 173","km","Sep 2025","Deck (hidden)",""),
# Desalination
("Desal",51,"GPA desalination plant capacity","1.2","MGD","","Deck",""),
("Desal",51,"GPA plant output Sep 2025","0.6","MGD","Sep 2025","Deck","Motor faults"),
("Desal",51,"GPA plant output 30 Oct 2025 (peak, 84% of capacity)","1.006","MGD","Oct 2025","Gwadar Pro 30 Oct 25","84%"),
("Desal",51,"GPA plant halted 5 Nov 2025 – technical malfunction","5 Nov 2025","date","","APP 5 Nov 25",""),
("Desal",51,"GPA plant output Dec 2026","0.40","MGD","Dec 2026","Deck","33% of capacity"),
("Desal",62,"GPA plant built 2023, operating since Dec 2023","2023","year","","Deck",""),
("Desal",79,"Existing desal plants in district: 9 (2 functional 0.8 MGD, 3 non-func 0.6, 4 abandoned 2.6)","9","count","Sep 2025","Deck (hidden)","Slide 51 lists 7 non-functional plants"),
("Desal",79,"Planned new desal plants","11 (5.75 MGD)","","Sep 2025","Deck (hidden)",""),
("Desal",64,"Karwat plant: 2 MGD, built 2004, ran 1 month; silting, survey errors, NAB investigation; revival Rs 1.5–2.5 bn","2","MGD","Oct 2026","Deck","Revival costs approximate (consultant to confirm)"),
("Desal",65,"FWO plant 0.2 MGD (2018, 3 yrs) – unpaid bills & land rent; revival Rs 100–200 mn","0.2","MGD","Oct 2026","Deck",""),
("Desal",67,"Sanghar plant 0.2 MGD (2004, 1 month) – housing scheme redundant","0.2","MGD","Oct 2026","Deck",""),
("Desal",69,"BDA Pasni & Jiwani plants 0.2 MGD each, never operated – NAB investigation","0.2","MGD","Oct 2026","Deck",""),
("Desal",63,"GPA residential plant 0.2 MGD (2002, 18 yrs) – life completed","0.2","MGD","Oct 2026","Deck",""),
("Desal",66,"Golden Palm Society plant 0.2 MGD functional","0.2","MGD","Oct 2026","Deck",""),
# Sunstar
("Groundwater",19,"Sunstar (Suntsar) wells supply","0.27–0.3","MGD","Dec 2026","Deck",""),
("Groundwater",98,"Sunstar aquifer potential","0.6","MGD","","Deck","Slide 115 says sustainable potential 1.0 MGD; slide 98 table 0.5"),
("Groundwater",115,"Proposed Sunstar–Palleri direct pipeline 45 km, ~Rs 800 mn under Omani grant, >70,000 residents","45","km","Dec 2025","Deck","Map label says new pipeline 25 km"),
# Storage
("Storage",8,"Gwadar city storage capacity (brief / reported)","3.1 / 10–12","MG","Dec 2026","Deck",""),
("Storage",8,"Storage cover Oct 2025 → Dec 2026","19 hrs → 2–3 days","","Dec 2026","Deck",""),
("Storage",22,"Additional storage required (Gwd 0.9, Pasni 0.94)","1.84","MG","Oct 2026","Deck","Slide flagged in notes: confirm or hide"),
("Network",8,"Distribution network / house connections","300 km / 16,000","","Dec 2026","Deck","15,000 (Feb) → 16,000"),
("Governance",71,"GDA took water supply responsibility from PHED","Aug 2025","date","","Deck",""),
("Governance",71,"GDA water supply project: ~150 km transmission + ~150 km distribution, 4 tanks (10 M gal)","11","Rs bn","","Deck",""),
("Governance",71,"Tanker operations cost","70","Rs crore","","Deck","= Rs 700 mn"),
("Governance",26,"No metering / tiered pricing; billing introduced (fixed domestic, usage commercial)","","","Dec 2026","Deck",""),
("Governance",26,"No published awareness/conservation campaign","","","Dec 2026","Deck",""),
# Weather
("Climate",23,"Gwadar normal Dec–Feb rain","70","mm","1991–2020","PMD normals","= 78% of annual"),
("Climate",23,"Balochistan rain Sep–Nov 2026 vs normal","-75.6","%","Nov 2026","PMD–NDMC drought alert 21 Nov 26",""),
("Climate",23,"PMD outlook Dec 26–Feb 27: rain slightly below normal; temp >1°C above normal","","","Dec 2026","PMD seasonal outlook 1–2 Dec 26",""),
("Climate",23,"Last winter (Dec 25–Feb 26) Balochistan got 74% of normal rain","-26","%","Feb 2026","PMD","Slide shows winter rain 36.6 mm (−26%)"),
("Climate",25,"Balochistan rain deficit 2026: Jul −41, Aug −12, Sep −68, Oct −80, Nov* −79","","%","2026","PMD/NDMC","*Nov = 1–20 Nov only"),
("Climate",25,"El Niño – NOAA: very strong, 77%","77","%","Dec 2026","NOAA CPC 10 Dec 26","Wording ambiguous: probability of what? Verify"),
("Climate",23,"Heaviest 24-h rain on record Gwadar: 145.8 mm (21 Feb 1987)","145.8","mm","","PMD station via Wikipedia",""),
("Context",0,"Gwadar deep-water port is a centrepiece of CPEC; district borders Iran (EXTERNAL CONTEXT, not in deck)","","","","External","Not in deck – context only"),
("Human impact",0,"Oct 2025: Gwadar residents protested the water crisis (EXTERNAL CONTEXT)","Oct 2025","date","Oct 2025","The Friday Times 11 Oct 2025","Not in deck – context only"),
("Derived",6,"Shadi Kaur fill level computed 12,500 / 37,000","34","%","10 Dec 2026","Derived from F54,F55","Deck shows 41/50/20%"),
("Derived",6,"Sawad fill level computed 200 / 45,000","0.4","%","10 Dec 2026","Derived from F61,F62","Deck shows 1.5% / 3%"),
("Derived",20,"13 imp gal ≈ 59 L; 40 imp gal ≈ 182 L (≈180) per person per day","59 / 182","L/person/day","","Derived (Engr Handbook Ch18: 4.5461 L/imp gal)","Assumes imperial gallons"),
("Desal",51,"Seven other desalination plants in the district non-functional (Karwat, FWO, Sanghar, GIEDA, BDA Pasni & Jiwani, GPA residential)","7","count","Dec 2026","Deck","Slide 79 (Sep 25): 3 non-func + 4 abandoned = 7 – consistent"),
("Groundwater",98,"Terrain generally devoid of potable sub-surface water except Sunstar aquifer","","","","Deck",""),
("Derived",0,"1 acre-foot = 1,233.5 m3 (≈1,230) ≈ half an Olympic pool (2,500 m3)","1,233.5","m3","","Engr Handbook Ch18 (43,560 cu ft × 0.02832)","Olympic pool 50×25×2 m = 2,500 m3 (FINA min depth 2 m)"),
("Way forward",102,"Outlying villages need better distribution and new storage tanks","","","","Deck (slides 42, 102)",""),
("Way forward",21,"Revive 3 of 7 non-functional desal plants (0.6 MGD) – not achieved","0.6","MGD","Dec 2026","Deck",""),
("Way forward",102,"Recharging Akra (0.8) and Sawad (3.5) would add 4.3 MGD","4.3","MGD","2035","Deck (hidden, long-term plan)",""),
("Way forward",102,"Mandate: no new strategic development project in Gwadar without a parallel sustainable water source","","","","Deck (hidden)",""),
("Mirani",49,"Mirani pipeline: execution / contract award awaited","awaited","","Dec 2026","Deck",""),
]
rows=[]
for i,(cat,sl,claim_cat_dummy,*rest) in enumerate([(r[0],r[1],None,*r[2:]) for r in R],1):
    claim,val,unit,date,src,flag=rest
    n,nu=norm(val,unit)
    rows.append({"id":f"F{i}","slide":sl,"slide_hidden":"Y" if hidden.get(sl) else "N","category":cat,"claim":claim,"value":val,"unit":unit,
                 "value_normalised":n,"unit_normalised":nu,"data_date":date,"source_as_given":src,"contradiction_flag":flag,
                 "verified":"not checked","verifying_source_url":"","note":"deck-only or internal figure; no public source sought yet"})
# merge verification if exists
vf=f"{W}/01_extract/verification.json"
if os.path.exists(vf):
    V=json.load(open(vf))
    for r in rows:
        if r["id"] in V: r.update(V[r["id"]])
with open(f"{W}/02_fact_ledger.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows),"rows;",sum(1 for r in rows if r["contradiction_flag"]),"flagged")
