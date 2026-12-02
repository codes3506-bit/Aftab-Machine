# KHABRI - I POST - TR CONST (RECOM TR)

76 s 3D flythrough of the RECOM TR only, alignment and figures from `Khabri_tr_2_dec_26.pptx`.

- Alignment digitised from the slide shapes (`scripts/parse.py`, `scripts/extract.py`), georeferenced to imagery by SIFT matching (post within 3 m).
- Imagery: Esri World Imagery Wayback release 49059 (Apr 2026, Maxar) via `scripts/fetch_wb.py`; terrain Copernicus GLO-30, VE x1.8, TERRAIN_HD=1.
- Render: `xvfb-run -a python3 scripts/film2.py 0 2280 2` (+ odd frames), needs the engine from branch `claude/nifty-rubin-jc6x0r`.
- RL profile scaled to the slide (RL 2 -> 153 m); climb drawn as an even design grade.
