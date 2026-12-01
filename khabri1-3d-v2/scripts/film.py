"""Khabri-1 track 3D film, v2: Opt 2 re-aligned on the GPS track (30 Nov-1 Dec 2026) with 1:8 hairpins to the hill post.
Usage: xvfb-run -a python3 film.py <frame0> <frame1> [stride]   -> frames/fNNNNN.jpg
"""
import os, sys, json, math, numpy as np
os.environ.setdefault('VE', '2.5')
sys.path.insert(0, '/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
from geo import *
from PIL import Image, ImageDraw
import cv2
from hud import *

VE = float(os.environ['VE']); W, H, FPS = 1920, 1080, 30
D = json.load(open(os.path.join(os.path.dirname(__file__) or '.', 'routes.json'))); Q = json.load(open('quant.json'))
O1, O2 = D['opt1'], D['opt2']
PE, PN = D['post']['E'], D['post']['N']

def arr(P, k): return np.array([p[k] for p in P])
E1, N1, C1, Z1, T1 = arr(O1, 'E'), arr(O1, 'N'), arr(O1, 'ch'), arr(O1, 'z'), [p['t'] for p in O1]
E2, N2, C2, Z2, T2 = arr(O2, 'E'), arr(O2, 'N'), arr(O2, 'ch'), arr(O2, 'z'), [p['t'] for p in O2]
# Opt 1 display chainage: map reconstructed line onto the surveyed stations (CHW 0.55 / tr head 4.0 / post 5.13 km)
c1_chw = C1[[i for i, t in enumerate(T1) if t == 'chw'][-1]]; c1_th = C1[[i for i, t in enumerate(T1) if t == 'new1'][0]]
S1 = np.interp(C1, [0, c1_chw, c1_th, C1[-1]], [0, 550, 4000, 5130]) / 1000
# Opt 1 rock cutting: last 300 m (display) before the pad
ROCK1 = (S1 >= 4.83) & (np.array(T1) != 'pad')
S2 = C2 / 1000
ROCK2 = np.array([(t == 'hp' and z >= 100) for t, z in zip(T2, Z2)])
ch2 = lambda t: S2[[i for i, x in enumerate(T2) if x == t][0]]
CH2 = dict(chw=S2[[i for i, x in enumerate(T2) if x == 'chw'][-1]], div=ch2('new'), toff=ch2('hp'), end=S2[-1])

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def fade(t, a, b, f=0.5): return min(seg(t, a, a + f), 1 - seg(t, b - f, b))
def lerp(a, b, u): return a + (b - a) * u

# ---------------------------------------------------------------- scene
from engine import Scene
S = Scene(W, H)
def hgt(E, N):
    e = np.asarray(E, float); n = np.asarray(N, float)
    if e.ndim == 0: return float(S.height(e[None], n[None])[0])
    return S.height(e, n)
LIFT = 2.5 * VE
W1 = np.c_[E1, N1, hgt(E1, N1) + LIFT]; W2 = np.c_[E2, N2, hgt(E2, N2) + LIFT]

def at(Es, Ns, Cs, ch):  # point on route at display chainage
    return float(np.interp(ch, Cs, Es)), float(np.interp(ch, Cs, Ns))
def heading(Es, Ns, Cs, ch, look=0.5):
    a = at(Es, Ns, Cs, max(ch - 0.1, 0)); b = at(Es, Ns, Cs, min(ch + look, Cs[-1]))
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))

def cam(tE, tN, dist, az, el, th=None):
    tz = (float(hgt(tE, tN)) if th is None else th * VE)
    a, e = math.radians(az), math.radians(el)
    eye = (tE - dist * math.cos(e) * math.sin(a), tN - dist * math.cos(e) * math.cos(a), tz + dist * math.sin(e))
    return eye, (tE, tN, tz), az

def angmix(a, b, u):
    d = (b - a + 180) % 360 - 180; return a + d * u

# ---------------------------------------------------------------- key places
def P(lon, lat): e, n = en(lon, lat); return float(e), float(n)
hp1 = D['hp1']; hp2 = D['hp2']
xmaj = [x for x in D['xings'] if x['ha'] > 1000]
xmaj_c = (xmaj[0]['lon'], xmaj[0]['lat']) if xmaj else None
# Taloband Rg crest: highest DEM cell within 3 km NE of the post
_g = np.mgrid[0:60, 0:60]; ge = PE + (_g[1] - 10) * 50.0; gn = PN + (_g[0] - 10) * 50.0
gz = hgt(ge.ravel(), gn.ravel()); k = int(np.argmax(gz)); TALO = (float(ge.ravel()[k]), float(gn.ravel()[k]))

def scr(E, N, lift=LIFT, need_vis=True):
    p = np.array([[E, N, float(hgt(E, N)) + lift]]); x, y, vis = S.visible(p, bias=0.002)
    if x[0] < 20 or x[0] > W - 20 or y[0] < 100 or y[0] > H - 20: return None
    if need_vis and not vis[0]: return None
    return (float(x[0]), float(y[0]))

# ---------------------------------------------------------------- tracks
def draw_track(img, Wp, cols, prog=1.0, width=7, alpha=1.0, outline=(20, 20, 20), dim=None, ghost=0.0):
    """img float HxWx3; cols (n,3) uint8 per vertex; prog 0..1 fraction of vertices drawn"""
    if alpha <= 0: return img
    x, y, vis = S.visible(Wp, bias=0.0025)
    n = len(Wp); m = int(round(prog * (n - 1)))
    L = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    def poly(lo, hi, w, col, a_):
        pts = []
        for k in range(lo, hi + 1):
            if vis[k] and -200 < x[k] < W + 200 and -200 < y[k] < H + 200: pts.append((x[k], y[k]))
            else:
                if len(pts) > 1: _pl(pts, w, col, a_)
                pts = []
        if len(pts) > 1: _pl(pts, w, col, a_)
    def _pl(pts, w, col, a_):
        p = (np.array(pts) * 8).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(L, [p], False, [c / 255 for c in col], max(1, int(w)), cv2.LINE_AA, shift=3)
        cv2.polylines(A, [p], False, a_, max(1, int(w)), cv2.LINE_AA, shift=3)
    if ghost > 0 and m < n - 1:
        poly(m, n - 1, width * 0.45, (240, 240, 240), ghost)
    if m > 0:
        poly(0, m, width + 4, outline, 0.85 * alpha)
        # colour runs
        k0 = 0
        for k in range(1, m + 1):
            if k == m or tuple(cols[k]) != tuple(cols[k0]):
                poly(k0, k, width, tuple(int(v) for v in cols[k0]), alpha); k0 = k
    A = np.clip(A, 0, 1)[..., None]
    return img * (1 - A) + L * A

def colors1():
    c = np.zeros((len(T1), 3), np.uint8)
    for i, t in enumerate(T1): c[i] = {'chw': C_CHW, 'exist': C_EX, 'new1': C_NEW1, 'pad': C_NEW1}[t]
    c[ROCK1] = C_ROCK; return c
def colors2():
    c = np.zeros((len(T2), 3), np.uint8)
    for i, t in enumerate(T2): c[i] = {'chw': C_CHW, 'exist': (150, 232, 248), 'new': C_OPT2, 'hp': C_OPT2, 'pad': C_OPT2}[t]
    c[ROCK2] = C_ROCK; return c
COL1, COL2 = colors1(), colors2()

def prog_idx(Sx, ch): return float(np.searchsorted(Sx, ch)) / (len(Sx) - 1)

# ---------------------------------------------------------------- timeline
TL = [('title', 0, 5), ('orient', 5, 11), ('chw', 11, 16), ('o1ex', 16, 25), ('o1new', 25, 36), ('o1post', 36, 41),
      ('o2ex', 41, 50), ('o2new', 50, 59), ('o2hp', 59, 75), ('o2post', 75, 81), ('cmp', 81, 90), ('scope', 90, 102)]
DUR = TL[-1][2]
def shot(t):
    for nm, a, b in TL:
        if a <= t < b: return nm, a, b
    return TL[-1]

ORI_E, ORI_N = (E1[0] + PE) / 2 - 300, (N1[0] + PN) / 2
def camera(t):
    nm, a, b = shot(t); u = (t - a) / (b - a)
    if nm == 'title':
        return cam(ORI_E, ORI_N + 1200, lerp(9800, 9000, u), 25, 34)
    if nm == 'orient':
        return cam(lerp(ORI_E, PE - 700, ease(u)), lerp(ORI_N + 1200, PN - 900, ease(u)), lerp(9000, 5200, ease(u)), lerp(25, 20, u), lerp(34, 33, u))
    if nm == 'chw':
        ch = lerp(0.05, 0.75, ease(u)); e, n = at(E1, N1, S1, ch)
        return cam(e, n, 1500, angmix(-30, heading(E1, N1, S1, 0.9, 1.5), 0.5), 30)
    if nm == 'o1ex':
        ch = lerp(0.7, 3.8, ease(u)); e, n = at(E1, N1, S1, ch)
        return cam(e, n, 1500, heading(E1, N1, S1, ch, 1.0), 31)
    if nm == 'o1new':
        ce, cn = at(E1, N1, S1, 4.55)
        return cam(lerp(ce, (ce + PE) / 2, ease(u)), lerp(cn, (cn + PN) / 2, ease(u)), lerp(1300, 1050, ease(u)), lerp(10, 25, u), lerp(30, 34, u))
    if nm == 'o1post':
        return cam(PE, PN, lerp(1050, 950, u), lerp(25, 32, u), 34)
    if nm == 'o2ex':
        ch = lerp(0.45, 2.8, ease(u)); e, n = at(E2, N2, S2, ch)
        return cam(e, n, 1500, heading(E2, N2, S2, ch, 1.0), 31)
    if nm == 'o2new':
        ch = lerp(2.8, 5.15, ease(u)); e, n = at(E2, N2, S2, ch)
        return cam(e, n, 1500, angmix(heading(E2, N2, S2, ch, 1.0), 60, seg(u, 0.6, 1.0) * 0.6), 31)
    if nm == 'o2hp':
        e0, n0 = at(E2, N2, S2, CH2['toff']); hc = (np.mean([h['ch'] for h in hp2]) / 1000)
        ec, nc = at(E2, N2, S2, hc)
        tE = lerp(e0, ec, seg(u, 0, 0.3)); tN = lerp(n0, nc, seg(u, 0, 0.3))
        tE = lerp(tE, (ec + PE) / 2, seg(u, 0.8, 1.0)); tN = lerp(tN, (nc + PN) / 2, seg(u, 0.8, 1.0))
        return cam(tE, tN, lerp(900, 430, seg(u, 0, 0.35)) + 190 * seg(u, 0.8, 1.0), lerp(80, 172, ease(u)), lerp(38, 52, seg(u, 0, 0.4)))
    if nm == 'o2post':
        ec, nc = at(E2, N2, S2, np.mean([h['ch'] for h in hp2]) / 1000)
        return cam(lerp((ec + PE) / 2, PE - 400, ease(u)), lerp((nc + PN) / 2, PN - 700, ease(u)), lerp(620, 2600, ease(u)), angmix(172, 25, ease(u)), lerp(50, 34, ease(u)))
    if nm == 'cmp':
        return cam(PE - 400 - 250 * u, PN - 700 - 100 * u, 2600 + 300 * u, 25 - 6 * u, 34)
    if nm == 'scope':
        return cam(PE - 650 - 200 * u, PN - 800 - 80 * u, 2900 + 200 * u, 19 - 5 * u, 34)

CREDIT = 'Imagery © Esri, Maxar, Earthstar Geographics · terrain Copernicus GLO-30 · Opt 2 aln from GPS track 30 Nov–1 Dec 2026 · Opt 1 from survey · vertical exaggeration ×2.5'

def legend_items(stage):
    base = [('CHW', C_CHW), ('Existing tr', C_EX), ('New tr 1:10', C_NEW1), ('Rock cutting', C_ROCK)]
    if stage >= 1: base += [('Opt 2 tr (GPS aln) · hairpins 1:8', C_OPT2)]
    return base

def f0(x): return f'{x:,.0f}'

def frame(t):
    nm, a, b = shot(t); eye, tgt, az = camera(t)
    img = S.render(eye, tgt, fov=42, sun_az=125, sun_el=30, haze=1.3)
    img = np.clip((img - 0.5) * 0.92 + 0.5 + np.array([0.05, 0.035, -0.01]), 0, 1)   # warm, soft desert look
    if nm == 'title': img = img * 0.7 + 0.3 * np.array([0.78, 0.8, 0.82])
    # ---------------- track progress
    p1 = 0.0; p2 = 0.0; a1 = 1.0; a2 = 1.0
    order = [x[0] for x in TL]; i = order.index(nm); u = (t - a) / (b - a)
    if i <= 1: p1 = 0.0
    elif nm == 'chw': p1 = prog_idx(S1, lerp(0.0, 0.55, seg(u, 0.1, 0.8)))
    elif nm == 'o1ex': p1 = prog_idx(S1, lerp(0.55, 4.0, seg(u, 0.0, 0.92)))
    elif nm == 'o1new': p1 = prog_idx(S1, lerp(4.0, 5.13, seg(u, 0.05, 0.9)))
    else: p1 = 1.0
    if i < order.index('o2ex'): p2 = 0.0
    elif nm == 'o2ex': p2 = prog_idx(S2, lerp(CH2['chw'], CH2['div'], seg(u, 0.05, 0.92)))
    elif nm == 'o2new': p2 = prog_idx(S2, lerp(CH2['div'], CH2['toff'], seg(u, 0.0, 0.92)))
    elif nm == 'o2hp': p2 = prog_idx(S2, lerp(CH2['toff'], CH2['end'], seg(u, 0.05, 0.85)))
    else: p2 = 1.0
    if i >= order.index('o2ex'): a1 = 0.55 if nm in ('o2ex', 'o2new', 'o2hp') else 0.85
    if p1 > 0: img = draw_track(img, W1, COL1, p1, width=7, alpha=a1)
    if p2 > 0:
        # Opt 2 shares CHW with Opt 1: start drawing from the turn-off
        img = draw_track(img, W2, COL2, p2, width=7, alpha=a2)
    base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    # ---------------- labels in the scene
    def L1(ch): return scr(*at(E1, N1, S1, ch))
    def L2(ch): return scr(*at(E2, N2, S2, ch))
    if nm == 'orient':
        al = fade(t, a + 0.8, b + 1)
        tag(base, scr(*TALO, need_vis=False), 'TALOBAND RG', (230, 230, 230), a=al, off=(0, -50))
        if xmaj_c: tag(base, scr(*P(*xmaj_c), need_vis=False), 'Shadi K (N bed)', (230, 230, 230), a=al, off=(-40, -40))
        tag(base, scr(E1[0], N1[0], need_vis=False), 'CHW', (230, 60, 60), fg=WHITE, a=al, off=(0, -44))
        pin_label(base, scr(PE, PN, need_vis=False), 'KHABRI-1 POST (NEW)  RL 133 m', GREEN, a=al, up=110)
        info_panel(base, 40, 160, 620, 'POST LOC', (60, 220, 120), [
            ("Grid 25°25'38.6\"N 63°26'23.2\"E", False), ('RL 133 m – hill post on SW nose of Taloband Rg', False),
            ('Opt 1: S spur zig-zags @ 1:10 – 5.13 km', False), (f'Opt 2: GPS aln + hairpins @ 1:8 – {CH2["end"]:.2f} km', True),
            ('Rise: 18 m (CHW) → 133 m (post)', False)], a=fade(t, a + 1.2, b + 1), line_sz=19, title_sz=22, gap=31)
    if nm == 'chw':
        tag(base, L1(0.02), 'Ch 0 (on CHW)', (30, 30, 34), fg=WHITE, a=fade(t, a + 0.6, b + 1))
        tag(base, L1(0.55), 'Leaves CHW 0.55 km', (30, 30, 34), fg=WHITE, a=seg(t, a + 3.2, a + 3.7) * fade(t, a, b + 1))
        info_panel(base, 1300, 130, 580, 'CH 0 – 0.55 KM  ·  ON CHW', C_CHW, [('On CHW (metalled) – common to both options', False), ('No work', True)], a=fade(t, a + 0.5, b))
    if nm == 'o1ex':
        for c, s_ in ((2.0, '2 km'), (3.0, '3 km')):
            tag(base, L1(c), s_, (30, 30, 34), fg=WHITE, a=seg(t, a + (c - 0.55) / 3.45 * 8.3, a + (c - 0.55) / 3.45 * 8.3 + 0.4) * fade(t, a, b + 1))
        info_panel(base, 1300, 130, 580, 'OPT 1 · CH 0.55 – 4.0 KM  ·  EXISTING TR', C_EX, [
            ('Existing jeepable tr  3.45 km', False), ('Improve to 14 ft – maint (dozer blade)', True),
            ('N xings (500 m) – 5x, 1x maj (Shadi K bed)', False), ('Gr: gravel nullah bed / silty sand', False)], a=fade(t, a + 0.4, b), title_sz=23)
    if nm == 'o1new':
        al = fade(t, a, b + 1)
        tag(base, L1(4.0), 'Tr head 4.0 km', (30, 30, 34), fg=WHITE, a=al, off=(60, -40))
        tag(base, L1(float(S1[[i_ for i_, x in enumerate(T1) if x == 'new1'][12]])), 'Bend-1  RL 49', (245, 160, 70), a=al * seg(t, a + 1.5, a + 2), off=(-70, -40))
        for k, h in enumerate(hp1):
            cd = float(np.interp(h['ch'], C1, S1)); ta = a + 1 + (cd - 4.0) / 1.13 * 8.8
            tag(base, scr(*at(E1, N1, S1, cd)), f'HP-{k + 1}  RL {h["rl"]:.0f}', (250, 205, 60), a=seg(t, ta, ta + 0.4) * al, off=(80 if k % 2 else -80, -36))
        tag(base, L1(4.98), 'Rock cutting 300 m', (210, 70, 210), fg=WHITE, a=seg(t, a + 9, a + 9.5) * al, off=(-90, -60))
        pin_label(base, scr(PE, PN, need_vis=False), 'KHABRI-1 POST (NEW)  RL 133 m', GREEN, a=al, up=120, maxx=1280)
        info_panel(base, 1300, 130, 580, 'OPT 1 · CH 4.0 – 5.13 KM  ·  NEW TR', C_NEW1, [
            ('New tr 1.14 km along marked route @ 1:10', True), ('Cut 4,410 m³  /  Fill 6,710 m³', False), ('Rock cutting 5,080 m³ (jack hammer)', True),
            ('Jack hammer 423 hrs', False), ('Gr: soft mudstone/clay → shale/sandstone', False), ('Elevation 40 → 133 m · zig-zags & hairpins', False)], a=fade(t, a + 0.4, b), title_sz=23)
    if nm in ('o1post', 'o2post'):
        pin_label(base, scr(PE, PN, need_vis=False), 'KHABRI-1 POST (NEW)  RL 133 m', GREEN, a=fade(t, a - 1, b + 1), up=120, maxx=1280)
        if nm == 'o2post':
            ec, nc = at(E2, N2, S2, 5.0)
            tag(base, scr(ec, nc, need_vis=False), 'Opt 2 · GPS aln', (0, 200, 235), a=fade(t, a + 0.5, b + 1), off=(-60, -44))
            e1c, n1c = at(E1, N1, S1, 4.3)
            tag(base, scr(e1c, n1c, need_vis=False), 'Opt 1 · S spur', (240, 80, 80), fg=WHITE, a=fade(t, a + 0.5, b + 1), off=(60, 44))
        info_panel(base, 1300, 130, 580, "POST LOC  40′ × 40′", (60, 220, 120), [
            ('Complete lvl pad at RL 131.2 m', True), ('Cut 270 m³ (rock 226 m³)', False), ('Jack hammer 30 hrs', False),
            ('Post pad: Dozer 7 · Excav 19 hrs · 7 days', False)] + ([('Both options end on the same pad', True)] if nm == 'o2post' else []), a=fade(t, a + 0.4, b))
    q = Q
    if nm == 'o2ex':
        al = fade(t, a, b + 1)
        tag(base, L2(CH2['chw']), f'Opt 2 turn-off Ch {CH2["chw"]:.2f}', (0, 200, 235), a=seg(t, a + 0.3, a + 0.8) * al, off=(0, -44))
        if xmaj:
            cx = xmaj[0]['ch'] / 1000; ta = a + 0.45 + (cx - CH2['chw']) / (CH2['div'] - CH2['chw']) * 8
            tag(base, L2(cx), 'Shadi K bed – maj N xing', (230, 230, 230), a=seg(t, ta, ta + 0.4) * al, off=(80, -44))
        tag(base, L2(CH2['div']), f'Take-off Ch {CH2["div"]:.2f} – new tr', (0, 200, 235), a=seg(t, a + 8.4, a + 8.8) * al, off=(0, -44))
        info_panel(base, 1300, 130, 580, f'OPT 2 · CH {CH2["chw"]:.2f} – {CH2["div"]:.2f} KM  ·  EXISTING TR', C_OPT2, [
            (f'Existing tr / kacha on GPS aln  {q["exist_km"]:.2f} km', False), ('Maint (dozer blade) & widen to 14 ft', True),
            (q['xing_ex_txt'], False), ('Gr: gravel nullah bed / silty sand · RL 10–20 m', False)], a=fade(t, a + 0.4, b), title_sz=22)
    if nm == 'o2new':
        al = fade(t, a, b + 1)
        for c in (3.0, 4.0, 5.0):
            ta = a + (c - CH2['div']) / (CH2['toff'] - CH2['div']) * 8.3
            tag(base, L2(c), f'{c:.0f} km', (30, 30, 34), fg=WHITE, a=seg(t, ta, ta + 0.4) * al)
        tag(base, L2(CH2['toff']), f'Foot of climb Ch {CH2["toff"]:.2f}  RL {q["rl_toff"]:.0f}', (0, 200, 235), a=seg(t, a + 8.2, a + 8.6) * al, off=(-60, -44))
        info_panel(base, 1300, 130, 580, f'OPT 2 · CH {CH2["div"]:.2f} – {CH2["toff"]:.2f} KM  ·  NEW TR', C_OPT2, [
            (f'New tr {q["new_km"]:.2f} km along foothill (GPS aln)', True), ('Grade ≤ 1:8 · 14 ft formation', False),
            (f'Cut {f0(q["new_cut"])} m³  /  Fill {f0(q["new_fill"])} m³ (assessed)', False), (q['xing_new_txt'], False),
            (f'Gr: silty sand / soft mudstone · RL {q["rl_div"]:.0f} → {q["rl_toff"]:.0f} m', False)], a=fade(t, a + 0.4, b), title_sz=22)
    if nm == 'o2hp':
        al = fade(t, a, b + 1)
        pts = []
        for k, h in enumerate(hp2):
            cd = h['ch'] / 1000; ta = a + 0.8 + (cd - CH2['toff']) / (CH2['end'] - CH2['toff']) * 12.8
            pts.append((k, h, scr(*at(E2, N2, S2, cd)), seg(t, ta, ta + 0.4) * al))
        vis_ = [p_ for p_ in pts if p_[2] is not None]
        if vis_:
            xs_ = [p_[2][0] for p_ in vis_]; ys_ = [p_[2][1] for p_ in vis_]
            colx = max(min(xs_) - 230, 140); order_ = sorted(vis_, key=lambda p_: -p_[0])
            y0_ = min(max(np.mean(ys_) - 22 * (len(order_) - 1), 130), 760 - 44 * len(order_))
            for j, (k, h, xy, aa) in enumerate(order_):
                ly = y0_ + 44 * j
                tag(base, xy, f'HP-{k + 1}  RL {h["rl"]:.0f}', (250, 205, 60), a=aa, off=(colx - xy[0], ly - xy[1]))
        if q['rock_hp'] > 0:
            cr = float(S2[np.where(ROCK2)[0][0]]); ta = a + 0.8 + (cr - CH2['toff']) / (CH2['end'] - CH2['toff']) * 12.8
            tag(base, L2(cr), 'Rock cutting (assessed)', (210, 70, 210), fg=WHITE, a=seg(t, ta + 0.6, ta + 1.0) * al, off=(0, 60))
        pin_label(base, scr(PE, PN, need_vis=False), 'KHABRI-1 POST (NEW)  RL 133 m', GREEN, a=al, up=120, maxx=1280)
        info_panel(base, 1300, 130, 580, f'OPT 2 · CH {CH2["toff"]:.2f} – {CH2["end"]:.2f} KM  ·  HAIRPINS', C_OPT2, [
            (f'New tr {q["hp_km"]:.2f} km @ 1:8 (steepest 1:{q["hp_max"]:.1f})', True), (f'{len(hp2)} hairpins (R 9–15 m) – zig-zags to the top', True),
            (f'Cut {f0(q["hp_cut"])} m³  /  Fill {f0(q["hp_fill"])} m³ (assessed)', False), (f'Rock cutting ~{f0(q["rock_hp"])} m³ above RL 100 (jack hammer)', False),
            (f'Elevation {q["rl_toff"]:.0f} → 133 m · cut/fill ≤ 4 m', False)], a=fade(t, a + 0.4, b), title_sz=22)
    if nm in ('cmp', 'scope'):
        pin_label(base, scr(PE, PN, need_vis=False), 'KHABRI-1 POST (NEW)  RL 133 m', GREEN, a=fade(t, a - 1, b + 1) * 0.9, up=110, maxx=940)
        ec, nc = at(E2, N2, S2, 4.2)
        tag(base, scr(ec, nc, need_vis=False), 'OPT 2 · GPS ALN · HAIRPINS 1:8', (0, 190, 230), a=fade(t, a - 1, b + 1) * 0.9, off=(-60, -50), sz=20)
    if nm == 'cmp':
        rows = [('Total tr', '5.13 km', (f'{CH2["end"]:.2f} km', 1)), ('Existing tr (maint)', '3.45 km · Ch 0.55–4.0', (f'{q["exist_km"]:.2f} km · Ch {CH2["chw"]:.2f}–{CH2["div"]:.2f}', 1)),
                ('N xings', '5x (500 m) · 1x maj', (q['xing_short'], 1)), ('New tr', '1.14 km @ 1:10 zig-zags', (f'{q["new_km"] + q["hp_km"]:.2f} km: foothill + hairpins', 1)),
                ('Hairpins', '1:10 zig-zags', (f'{len(hp2)} HPs @ 1:8 · {q["hp_km"]:.2f} km', 1)), ('Elevation', '18 → 133 m', ('18 → 133 m', 1)),
                ('Cut / fill', '4,410 / 6,710 m³', (f'{f0(q["cut"])} / {f0(q["fill"])} m³', 1)), ('Rock', '5,080 m³ rock cutting', (f'~{f0(q["rock"])} m³ (assessed)', 1)),
                ('Dozer / Excav hrs', '345 / 481 (+700 J/H)', (f'{q["doz"]} / {q["exc"]} (+{q["jh"]} J/H)', 1)), ('POL (lit)', '33,975', (f0(q['pol']), 1)), ('Days', '67', (str(q['days']), 1)),
                ('Plt / Eqpt', 'Dozer · Excav · J/hammer', ('Dozer · Excav · J/hammer', 1))]
        table_panel(base, 950, 112, 930, 'OPTION COMPARISON', ['', 'OPT 1 · S spur zig-zags', 'OPT 2 · GPS aln + hairpins'], rows, [976, 1190, 1520],
                    a=fade(t, a + 0.3, b), head_cols=[None, (70, 80, 100), (20, 130, 170)], rowh=42)
    if nm == 'scope':
        al = fade(t, a + 0.3, b + 2)
        if al > 0:
            L = ov(base); x, y, w = 1112, 112, 768
            rows = q['rows']
            hgt_ = 120 + 200 + 6 * 30 + 40 * (len(rows) + 1) + 100
            shadow_box(L, (x, y, x + w, y + hgt_), fill=PANEL + (242,))
            d = ImageDraw.Draw(L)
            d.text((x + 26, y + 34), 'OPT 2 · GPS ALN · HAIRPINS TO HILL POST', font=F(27), fill=C_OPT2, anchor='lm')
            d.text((x + 26, y + 68), 'SCOPE OF WORK & RESOURCES', font=F(18), fill=GOLD, anchor='lm')
            tw = (w - 52 - 16) / 2
            stat_tile(d, (x + 26, y + 94, x + 26 + tw, y + 180), f'{CH2["end"]:.2f} km', 'Total tr (CHW → post RL 133)')
            stat_tile(d, (x + 42 + tw, y + 94, x + w - 26, y + 180), f'{q["new_km"] + q["hp_km"]:.2f} km', f'New tr (incl {q["hp_km"]:.2f} km hairpins 1:8)')
            stat_tile(d, (x + 26, y + 192, x + 26 + tw, y + 278), f'{f0(q["pol"])} lit', 'POL (assessed)')
            stat_tile(d, (x + 42 + tw, y + 192, x + w - 26, y + 278), f'{q["days"]} days', 'Total effort')
            yy = y + 306
            for s_ in q['bullets']:
                d.ellipse((x + 30, yy - 4, x + 38, yy + 4), fill=C_OPT2); d.text((x + 48, yy), s_, font=F(17, 'Regular'), fill=WHITE, anchor='lm'); yy += 30
            yy += 10; cx = [x + 26, x + 430, x + 525, x + 620, x + 705]
            for c_, s_ in zip(cx, ['Tr const', 'Dozer hrs', 'Excav hrs', 'POL (lit)', 'Days']): d.text((c_, yy), s_, font=F(17), fill=GOLD, anchor='lm')
            yy += 40
            for r, row in enumerate(rows):
                last = r == len(rows) - 1
                if last: d.rounded_rectangle((x + 16, yy - 18, x + w - 16, yy + 18), 6, fill=(150, 110, 30, 235))
                elif r % 2 == 0: d.rectangle((x + 16, yy - 18, x + w - 16, yy + 18), fill=(30, 40, 70, 242))
                for c_, s_ in zip(cx, row): d.text((c_, yy), str(s_), font=F(17, 'Bold' if last or c_ != cx[0] and False else ('Bold' if last else 'Regular')), fill=WHITE, anchor='lm')
                yy += 40
            yy += 8
            d.text((x + 26, yy), q['basis'], font=F(14, 'Regular'), fill=(210, 215, 225), anchor='lm'); yy += 30
            d.text((x + 26, yy), 'Plt/Eqpt:  1x Dozer  ·  1x Excavator  ·  1x Jack hammer (compressor)', font=F(17), fill=WHITE, anchor='lm'); yy += 30
            d.text((x + 26, yy), 'Aln: GPS track (AlpineQuest) · hairpins designed on Cop GLO-30 · assessed – confirm on gnd', font=F(15), fill=PALE, anchor='lm')
            alpha_comp(base, L, al)
    # ---------------- HUD
    if nm != 'title':
        header(base, 'CHW – KHABRI-1 POST TR (NEW)', a=seg(t, 5, 5.6))
        stage = 1 if i >= order.index('o2ex') else 0
        if nm not in ('orient', 'cmp', 'scope'): legend(base, legend_items(stage), a=fade(t, a, b + 1) if nm != 'o2post' else 1)
        compass(base, az)
        credit(base, CREDIT)
        if nm not in ('orient', 'cmp', 'scope'):
            ser = []
            ghost1 = (S1, Z1, (200, 205, 215), 2, 0.6)
            ser.append(ghost1)
            m1 = int(round(p1 * (len(S1) - 1)))
            if m1 > 0: ser.append((S1[:m1 + 1], Z1[:m1 + 1], COL1[:m1 + 1], 4, 1.0 if stage == 0 else 0.6))
            m2 = int(round(p2 * (len(S2) - 1)))
            if stage: ser.append((S2[:m2 + 1], Z2[:m2 + 1], COL2[:m2 + 1], 4, 1.0))
            if stage and m2 > 0: mk = (S2[m2], Z2[m2]); head = f'Opt 2  Ch {S2[m2]:.2f} km   RL {Z2[m2]:.0f} m'
            elif m1 > 0: mk = (S1[m1], Z1[m1]); head = f'Ch {S1[m1]:.2f} km   RL {Z1[m1]:.0f} m'
            else: mk = None; head = ''
            profile(base, ser, mk, head, a=fade(t, a, b + 1) if nm != 'o2post' else 1)
    else:
        L = ov(base); d = ImageDraw.Draw(L); al = fade(t, 0, 5.4, 0.6)
        lg = LOGO23.resize((230, 222), Image.LANCZOS); L.alpha_composite(lg, (W // 2 - 115, 250))
        shadow_box(L, (330, 520, 1590, 600), r=10, fill=NAVY + (245,))
        d = ImageDraw.Draw(L); d.text((W / 2, 561), 'SVY – CONST OF NEW TR TO KHABRI-1 POST', font=F(42), fill=WHITE, anchor='mm')
        shadow_box(L, (470, 618, 1450, 662), r=8, fill=(20, 26, 60, 240))
        d = ImageDraw.Draw(L); d.text((W / 2, 640), f'3D Flythrough  ·  Opt 2 on GPS aln, hairpins 1:8  ·  {CH2["end"]:.2f} km  ·  RL 18 m → 133 m', font=F(24, 'BoldItalic'), fill=GOLD, anchor='mm')
        alpha_comp(base, L, al)
    # end fade
    out = np.asarray(base.convert('RGB')).astype(np.float32)
    k = min(seg(t, 0, 0.6), 1 - seg(t, DUR - 0.8, DUR)); out *= k
    return out.astype(np.uint8)


if __name__ == '__main__':
    f0_, f1_ = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    os.makedirs('frames', exist_ok=True)
    for f in range(f0_, f1_, st):
        fn = f'frames/f{f:05d}.jpg'
        if os.path.exists(fn) and os.environ.get('FORCE') != '1': continue
        Image.fromarray(frame(f / FPS)).save(fn, quality=93)
        print(f, flush=True)
