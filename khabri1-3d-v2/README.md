# Khabri-1 track 3D film – v2 (Opt 2 on the GPS alignment, 1:8 hairpins)

Remake of `Khabri1_Track_3D_Final_1080p.mp4` (84 s) with **Option 2 re-aligned** on the GPS track
`inputs/final_alignment_gps.kmz` (AlpineQuest, 30 Nov – 1 Dec 2026). Option 2 now climbs **to the hill post
(RL 133 m)** with hairpins at a constant **1:8**, instead of ending at the foothill post (RL 26 m).

| Output | |
|---|---|
| `Khabri1_Track_3D_v2_1080p.mp4` | 1920×1080, 30 fps, H.264 + AAC, ~102 s |
| `Khabri1_Opt2_GPS_Hairpins_1in8.kmz` | Opt 2 centre line by section + HP-1…HP-7 + post (opens in Google Earth) |
| `opt2_hairpins_plan.jpg` | plan of the climb on 0.5 m imagery with 5 m contours (red = GPS walk, yellow = designed tr) |
| `data/routes.json`, `data/quant.json` | geometry (lon/lat/RL/chainage per 5 m) and the quantities behind every figure in the film |

## Opt 2 as designed

| Ch (km) | Section | Basis |
|---|---|---|
| 0 – 0.54 | CHW, no work (common with Opt 1) | GPS drive |
| 0.54 – 2.83 | Existing tr / kacha, maint + widen to 14 ft (2.29 km) | GPS track, smoothed |
| 2.83 – 5.21 | New tr along the foothill (2.38 km), grade ≤ 1:8 | GPS track, smoothed |
| 5.21 – 5.90 | **New tr, 7 hairpins @ 1:8** (0.67 km), RL 50 → 133 | designed in a ±60 m corridor around the GPS climb |
| 5.90 | Post pad 40′×40′ at RL 131.2 (unchanged from survey) | survey |

Hairpin climb: road profile fixed at 1:8 (steepest pitch 1:8.0, overall 1:8.05), bends R 9–15 m, min leg 24 m,
cut/fill held within ±4 m of ground, searched with an A* over (position, heading, leg, road level) on the DEM.

## Method notes (all **assessed** – confirm on ground)
- Terrain: Copernicus GLO-30. At the summit the DEM reads ~10 m above the surveyed post RL (143 vs 133); a linear
  correction from 0 m at RL 50 to −10 m at the summit is applied so the RLs match the survey (Bend-1 RL 49, post RL 133).
- Cut/fill: 14 ft formation, 1:1 cut / 1.5:1 fill side slopes, side-long benching from the DEM cross-slope,
  +150 m³ cut / 60 m³ fill per hairpin bend. Rock: 60 % of cut above RL 100 on the climb.
- N xings: D8 flow accumulation on GLO-30; maj > 1,000 ha, med > 10 ha, min 3–10 ha.
- POL / hours: the user's saved standards (`userstd.json`: dozer 27 lph, excav 20 lph, maint 16 / cut-fill 80 / nullah 80 hr/km at
  20 ft scaled to 14 ft, excav 1,200 cft/hr, dozing spoil 95 m³/hr, +10 %, 8 hr day); jack hammer 12 m³/hr and 21.5 lph as implied by
  the Opt 1 survey figures.
- **Opt 1** figures are unchanged from the survey. Its line in the film is redrawn in the same S-spur corridor (the original
  geometry file was not available), with chainages mapped onto the surveyed stations (0.55 / 4.0 / 5.13 km).

## Re-running
Needs the terrain engine from branch `claude/nifty-rubin-jc6x0r` (`skills/recce-track-flythrough/khabri1/`: `engine.py`, `geo.py`, `fetch.py`)
and its imagery/DEM cache under `/home/user/khabri/tiles` (`fetch.py` + the GLO-30 COG `Copernicus_DSM_COG_10_N25_00_E063_00_DEM`).

```
python3 flow.py                                         # flow accumulation for N xings
python3 hairpin2.py 60 4 3 133 10 0.3 a.json            # Opt 2 climb @ 1:8  (corridor m, max cut/fill m, min leg, target RL, HP cost, corridor wt)
OPT1=T1 GR=10 python3 hairpin2.py 70 4 3 131 10 0.3 o1a.json   # Opt 1 redraw @ 1:10
python3 assemble.py o1a.json && python3 quant.py && python3 kmz.py
xvfb-run -a python3 film.py 0 3060 2 & xvfb-run -a python3 film.py 1 3060 2   # frames/ (2 workers ≈ 15 GB RAM limit)
```
