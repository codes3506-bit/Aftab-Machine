# Style system: Running Dry

- Fonts (embedded locally, OFL): Noto Serif for titles and names (suggested by Adobe's type palette tool for a "serious" feel); Inter for data, labels and captions. Files in `fonts/`.
- Tokens: `tokens.css`. The categorical palette passed the dataviz validator in dark mode on #0B2A3F (CVD worst ΔE 10.1). All text colours reach at least 4.5:1 contrast.
- Frames: `frames.html?f=title|map|chart|photo|sources`, rendered by `../scripts/shoot_frames.js`, which also checks for text below 42 px and text outside the 96/54 px safe area. All five pass.
- Map: Esri World Imagery (z10 mosaic via `../scripts/fetch_tiles.py`), desaturated. Coordinates for Gwadar and Mirani Dam come from the Mapbox geocoder (Mirani Dam = Wikidata Q6872871). The other dams still need geocoding and checking against imagery in Phase 3.
- Photo frame: s10_1 is shown as is (crop and scale only, no content edits), credited "Photo: from the brief".
