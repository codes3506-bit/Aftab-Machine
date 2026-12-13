# 00 — Toolkit inventory (Gwadar water-crisis explainer)

Session date: 13 Dec 2026. Environment: cloud container, 4 CPU, 15 GB RAM, Linux. Network is allow-listed (see "Network limits" below).

## 1. API keys / paid services

Checked for environment-variable *names* only (values never printed): ELEVENLABS, HEYGEN, RUNWAY, MAPBOX, VIDEODB, OPENAI, REPLICATE, FAL, SUNO, KLING, LUMA.

| Service | Key present? | Usable? | Fallback |
|---|---|---|---|
| ElevenLabs (VO) | No | No | **Kokoro-82M (ONNX)**, local; model files reachable from GitHub releases. English voices only. |
| HeyGen / Synthesia (avatar) | No | No | No presenter. The brief doesn't need one. |
| Runway / Kling / Luma / Veo (AI B-roll) | No | No | No AI video. Use deck photos, maps, and the Esri/Copernicus imagery listed below. |
| Suno (music) | No | No | Procedurally synthesised ambient score (numpy + ffmpeg), royalty-free by construction |
| VideoDB | No; MCP failed to connect (proxy 403) | No | ffmpeg timeline, subtitles and burn-in |
| Mapbox | Via **MCP server** (server-side token) | Yes | Also Esri World Imagery tiles and Copernicus DEM 30 m (both allow-listed) |

If you want ElevenLabs, add the key through the environment's network-secret form. I would ask for it with `request_credential` and would never paste it in chat.

## 2. Skills requested in the brief: present / missing

| Requested | Status | Use / equivalent |
|---|---|---|
| superpowers:brainstorming / writing-plans / executing-plans | Present | Phase 2 planning; plan file before Phase 3 |
| zizi-skills:planning | Present | Planning |
| anthropic-skills:pptx | Present, **used** | slide text, notes, tables, chart data, slide renders |
| anthropic-skills:pdf | Present | No PDFs linked in deck (only scanned PC-I extracts as images, s110_x) |
| anthropic-skills:pdf-reading, anthropic-skills:file-reading | **Not installed** | python-pptx / pptx skill scripts |
| social-media-skills:content-research-and-sourcing | Present | Fact-check pass (Phase 2) |
| mattpocock-skills:research | Present | Fact-check pass |
| anthropic-skills:deep-research | Present | Optional deeper verification of flagged rows |
| data:validate-data | Present | Ledger arithmetic checks (Phase 2) |
| civil-engineering-reference (as `civil-engineering-reference:civil-engineering-reference`) | Present (different prefix) | Storage, dead storage, evaporation, losses explanations |
| engr-handbook-tfc-qty-conversions | Present, **used** | AF→m³, imp/US gal→L factors in ledger (Ch 18) |
| social-media-skills: storytelling-and-narrative, scripting-and-storyboarding, youtube-long-form, hook-writer, educational-content-and-how-to, data-and-original-research, writing-style-and-tone | Present | Script and storyboard |
| zizi-skills:plain-language | Present | Script |
| humanizer:humanizer | Present | Final VO pass |
| dataviz | Present | Palette + contrast validator; chart specs |
| data:create-viz, data:data-visualization | Present | Chart builds |
| social-media-skills:infographic-and-data-viz | Present | Chart storytelling |
| ui-ux-behaves:ui-ux-chart | Present | KPI / stat-tile rules |
| geoai:cartography-geoviz, geoai:terrain-hydrology | Present | Locator/zoom maps; catchment view from Copernicus DEM |
| geoai:remote-sensing-analysis / change-detection | Present | Optional: reservoir-extent comparison from imagery, if reliable dated imagery is reachable |
| create-my-maps:createmap | Present | Probably not needed (it makes Google My Maps-style output) |
| Mapbox MCP (static_map_image_tool, elevation_tool) | Connected | Static basemaps, elevation spot checks |
| Felt Maps MCP | Connected | Alternative basemap/export, if Mapbox styling falls short |
| Mermaid Chart MCP | Connected | Supply-chain diagram (source → dam/plant → pipeline/tanker → households) |
| anthropic-skills:frontend-design | **Not installed under that name**; `frontend-design:frontend-design` present | Scene design |
| zizi-skills:design-guide | Present | Design system |
| Adobe MCP `suggest_type_palettes`, `font_recommend` | Connected | Type pairing (final fonts are Google Fonts, embedded locally) |
| anthropic-skills:video-making | **Not installed** | I follow the render rules written into the brief (per-scene MP4, identical encoder settings, temp-name → rename on exit 0, concat `-c copy`, −14 LUFS) |
| HyperFrames by HeyGen MCP | Connected | Its workflow puts a preset effect on the *user's own clip*, through a panel. Not suitable for whole scenes, so the **fallback is local HTML/GSAP → Playwright frame capture → ffmpeg** |
| video-shotcraft:video-shotcraft | Present | Camera moves on photos |
| videodb:video-edit / video-subtitles / subtitles | Skills present, **MCP down + no key** | ffmpeg |
| social-media-skills: ai-video, veo-3, runway, kling, luma, image-prompt, nano-banana, flux | Present, **no keys** | Not used. No AI B-roll planned (see REPORT) |
| social-media-skills: heygen, synthesia | Present, no keys | Not used |
| social-media-skills:ai-voiceover | Present | Voice direction; Kokoro fallback |
| Adobe MCP `media_enhance_speech` | Connected | Optional VO clean-up. **This uploads the audio to Adobe**, so I need your OK first; local ffmpeg de-noise is the alternative |
| social-media-skills: ai-music-and-sound, suno | Present (no Suno key) | Music/SFX direction; synthesised score |
| social-media-skills:captions-and-clipping | Present | SRT + burnt-in captions |
| WhisperAI MCP | Connected | Optional caption-sync check by transcribing the final VO (it uploads audio). Default plan: captions are built from the known script timings instead |
| social-media-skills: thumbnail-design, youtube-publishing-and-metadata, platform-specs-and-validation, youtube-shorts, cross-platform-repurposing | Present | Packaging, teaser |
| superpowers:verification-before-completion | Present | Final QA |
| zizi-skills:adversarial-review | Present | Independent review pass (plus a fresh subagent) |

## 3. Everything else installed: relevance

| Name (group) | Use in this job |
|---|---|
| social-media-skills: quote-cards-and-text-graphics, design-and-templates, short-form-video-script, reels-script, story-writer | Teaser / lower-thirds: **secondary** |
| social-media-skills (all other ~80: growth, SEO, platform posting, DMs, ads, community, monetisation, etc.) | Not relevant: social growth tooling |
| zizi-skills: design-assets, frontend, information-architecture, research-methods, source-driven-development | Possible minor use: design/research support |
| zizi-skills (app-store, code-quality, database, infra, marketing, monitoring, security, tdd, grant-writing, git-sync, i18n, …) | Not relevant: software/business ops |
| superpowers (others: TDD, debugging, git worktrees, code review, writing-skills) | systematic-debugging if render breaks; rest not relevant |
| mattpocock-skills (others) | Not relevant: code workflow |
| design:accessibility-review, design:design-critique | **Used in QA**: contrast/readability critique |
| design (others), data (sql/dashboard/stats/explore) | data:statistical-analysis possibly for ledger checks; rest not relevant |
| geoai (others: arcgis-pro, GEE, postgis, lidar, deep-learning, mcda, movement, network, spatial-stats, geostatistics, geo-data-engineering) | geo-data-engineering maybe (reprojection); rest not relevant: no such data |
| figma:*, canva:*, Canva MCP, Figma MCP | Not relevant: local HTML pipeline chosen |
| obsidian*, vault-anything, claude-memory, headroom, cco*, task-observer, omniout | Not relevant: notes/context tooling |
| chrome-extension-builder:* | Not relevant: browser extension dev |
| searchfit-seo:*, marketing:*, hyper-marketing:*, small-business:*, brand-voice:* | Not relevant: SEO/marketing/business ops |
| brightdata-plugin:* | Not relevant: scraping (no allowed host) |
| military-report-expression, military-staff-writing, military-terms-glossary, service-abbreviations | **Used for reading the deck**: expands its military abbreviations (AOR, Sup, Tx, aval, cfm…). Not for the script voice |
| pol-work-days-calculator, tafsir, ref-quran, data-protection:*, ada-pdf-compliance, prompt-crafter, caveman, agent-army, github-portfolio-builder, contentasoft-cad-converter, desktop-commander:*, pdf-viewer:*, claude-md-*, claude-code-setup, update-config, keybindings-help, loop, run, plugin-authoring, code-review, simplify, security-review, init, claude-api, session-start-hook | Not relevant: unrelated domains |
| anthropic-skills: docx, xlsx, docs, google-workspace, morning, skill-creator, import-memory, artifact-emulator, browser/computer-use skills | Not relevant: other formats/tools |

## 4. MCP servers

| Server | State | Use |
|---|---|---|
| Mapbox | Connected | Basemaps, geocoding checks, elevation |
| Felt Maps | Connected | Backup cartography |
| Mermaid Chart | Connected | Supply-chain diagram |
| Adobe | Connected | Type palettes, font recs; speech enhancement only with your OK (upload) |
| HyperFrames by HeyGen | Connected | Evaluated, not used (clip-effect workflow, not scene compositing) |
| WhisperAI | Connected | Optional caption QA (upload) |
| Consensus / Elicit / PubMed | Connected | Optional peer-reviewed context on Makran hydrology / desalination |
| TomTom Maps | Connected | Geocode cross-check of dam coordinates |
| claude-artifacts, Claude_Docs | Connected | Not used: you asked for nothing to be published |
| Canva, Figma, tldraw, Taste Engine, Higgsfield (read-only), Montage, EM_x, Trimble, Graphify, Zapier, Gmail, Bird, Clinical Trials, Google Drive/Calendar | Connected | Not relevant: posting/design-SaaS/other domains |
| videodb, 8b, brand-voice (atlassian/box/gong/granola), data (bigquery/definite/hex), engineering (github/asana/linear/pagerduty), marketing (ahrefs/amplitude/klaviyo/similarweb/supermetrics), small-business (~20), prisma, resumenext, cad-converter, hyperfx | **Failed to connect** (mostly proxy 403) | None needed except videodb (ffmpeg replaces it) |
| PDF_net, Perplexity_Computer, datadog | Need sign-in | Not needed |

## 5. Local tooling

ffmpeg/ffprobe (libx264, aac, ebur128, loudnorm) · LibreOffice + pdftoppm · Node 22 + Playwright/Chromium · Python 3 (python-pptx, Pillow, numpy; scipy installable from PyPI) · 119 system fonts; Google Fonts reachable for local embedding.

## 6. Network limits that shape the plan

Allowed and useful: GitHub releases (Kokoro TTS model), PyPI/npm, Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`), Esri World Imagery tiles, Copernicus DEM 30 m, AWS elevation tiles. **Blocked:** huggingface.co (most open TTS/music models), Microsoft edge-tts endpoint, VideoDB.
