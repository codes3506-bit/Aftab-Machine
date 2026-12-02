"""KHABRI - I POST - TR CONST : RECOM TR 3D flythrough (alignment from GR RECCE slide, 2 Dec 26).
Usage: xvfb-run -a python3 film2.py <frame0> <frame1> [stride]
"""
import os, sys, json, math, numpy as np
os.environ.setdefault('VE', '1.8'); os.environ.setdefault('TERRAIN_HD', '1')
sys.path.insert(0, '/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1')
sys.path.insert(0, '/home/user/khabri/opt2')
from geo import *
from PIL import Image, ImageDraw
import cv2
from hud import *

VE = float(os.environ['VE']); W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(f'{HERE}/route.json'))
E, N, S, RL, T = np.array(R['E']), np.array(R['N']), np.array(R['S']), np.array(R['rl']), R['t']
PE, PN = [float(v) for v in en(63.43978, 25.42739)]
C_TER, C_FOOT, C_CLB = (255, 212, 0), (255, 140, 0), (255, 40, 40)
COL = np.array([{'ter': C_TER, 'foot': C_FOOT, 'climb': C_CLB}[t] for t in T], np.uint8)
PH = [Image.open(f'/home/user/khabri/pptx/x/ppt/media/image{k}.jpeg').convert('RGB') for k in (8, 6, 7, 5)]

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def fade(t, a, b, f=0.5): return min(seg(t, a, a + f), 1 - seg(t, b - f, b))
def lerp(a, b, u): return a + (b - a) * u
def angmix(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u

from engine import Scene
Sc = Scene(W, H)
def hgt(e, n):
    e = np.asarray(e, float); n = np.asarray(n, float)
    if e.ndim == 0: return float(Sc.height(e[None], n[None])[0])
    return Sc.height(e, n)
WP = np.c_[E, N, hgt(E, N) + 3.0 * VE]
def at(ch): return float(np.interp(ch, S, E)), float(np.interp(ch, S, N))
def cam(tE, tN, dist, az, el):
    tz = hgt(tE, tN); a, e = math.radians(az), math.radians(el)
    return (tE - dist * math.cos(e) * math.sin(a), tN - dist * math.cos(e) * math.cos(a), tz + dist * math.sin(e)), (tE, tN, tz), az
def scr(e, n, need_vis=False):
    x, y, vis = Sc.visible(np.array([[e, n, hgt(e, n) + 3 * VE]]), bias=0.002)
    if x[0] < 20 or x[0] > W - 20 or y[0] < 100 or y[0] > H - 20: return None
    if need_vis and not vis[0]: return None
    return (float(x[0]), float(y[0]))

def draw_track(img, prog, width=7):
    x, y, vis = Sc.visible(WP, bias=0.003); n = len(WP); m = int(round(prog * (n - 1)))
    if m < 1: return img
    L = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    def run(lo, hi, w, col, a_):
        pts = []
        def flush():
            if len(pts) > 1:
                p = (np.array(pts) * 8).astype(np.int32).reshape(-1, 1, 2)
                cv2.polylines(L, [p], False, [c / 255 for c in col], int(w), cv2.LINE_AA, shift=3); cv2.polylines(A, [p], False, a_, int(w), cv2.LINE_AA, shift=3)
        for k in range(lo, hi + 1):
            if vis[k] and -300 < x[k] < W + 300 and -300 < y[k] < H + 300: pts.append((x[k], y[k]))
            else: flush(); pts = []
        flush()
    run(0, m, width + 4, (15, 15, 15), 0.85)
    k0 = 0
    for k in range(1, m + 1):
        if k == m or tuple(COL[k]) != tuple(COL[k0]): run(k0, k, width, tuple(int(v) for v in COL[k0]), 1.0); k0 = k
    A = np.clip(A, 0, 1)[..., None]; return img * (1 - A) + L * A

def prog_of(ch): return float(np.searchsorted(S, ch)) / (len(S) - 1)

TL = [('title', 0, 5), ('orient', 5, 13), ('ter', 13, 25), ('foot', 25, 37), ('climb', 37, 55), ('post', 55, 62), ('scope', 62, 76)]
DUR = TL[-1][2]
def shot(t):
    for nm, a, b in TL:
        if a <= t < b: return nm, a, b
    return TL[-1]

MID_E, MID_N = at(2.0)
def camera(t):
    nm, a, b = shot(t); u = (t - a) / (b - a)
    if nm == 'title': return cam(MID_E, MID_N + 400, lerp(9000, 8400, u), 15, 34)
    if nm == 'orient': return cam(lerp(MID_E, MID_E + 100, u), lerp(MID_N + 400, MID_N + 600, u), lerp(8400, 6200, ease(u)), lerp(15, 5, u), 34)
    if nm == 'ter':
        e, n = at(lerp(0.1, 1.15, ease(u))); return cam(e, n, 2600, lerp(-20, -10, u), 38)
    if nm == 'foot':
        e, n = at(lerp(1.2, 2.95, ease(u))); return cam(e, n, 2600, lerp(-10, 5, u), 38)
    if nm == 'climb':
        c0e, c0n = at(3.0); c1e, c1n = at(3.7)
        return cam(lerp(c0e, c1e, ease(u)), lerp(c0n, c1n, ease(u)), lerp(2500, 2100, ease(u)), lerp(10, 25, u), lerp(38, 46, ease(u)))
    if nm == 'post':
        ce, cn = at(3.7); return cam(lerp(ce, (ce + PE) / 2, u), lerp(cn, (cn + PN) / 2, u), 2100, lerp(25, 35, u), 46)
    if nm == 'scope':
        return cam(MID_E - 300 * u, MID_N + 500, lerp(5200, 5600, u), lerp(20, 12, u), 36)

CREDIT = 'Imagery © Esri, Maxar (Wayback Apr 2026) · terrain Copernicus GLO-30 · tr aln & RLs from GR RECCE slide (2 Dec 26) · vertical exaggeration ×1.8'
def legend_items(): return [('Terrace', C_TER), ('Foothills', C_FOOT), ('Climb - 3x HP', C_CLB), ("Post 40'x40'", (40, 200, 90))]

def photos(base, x, y, a):
    if a <= 0: return
    L = ov(base); shadow_box(L, (x, y, x + 540, y + 300), fill=PANEL + (240,))
    d = ImageDraw.Draw(L); d.text((x + 20, y + 24), 'GR RECCE', font=F(20), fill=GOLD, anchor='lm')
    for k, im in enumerate(PH):
        th = im.resize((244, 118), Image.LANCZOS); L.paste(th, (x + 20 + (k % 2) * 256, y + 46 + (k // 2) * 124))
    alpha_comp(base, L, a)

def frame(t):
    nm, a, b = shot(t); u = (t - a) / (b - a); eye, tgt, az = camera(t)
    img = Sc.render(eye, tgt, fov=42, sun_az=125, sun_el=32, haze=1.2)
    if nm == 'title': img = img * 0.72 + 0.28 * np.array([0.78, 0.8, 0.82])
    p = {'title': 0, 'orient': 0, 'ter': prog_of(lerp(0, 1.2, seg(u, 0.05, 0.9))), 'foot': prog_of(lerp(1.2, 3.0, seg(u, 0.0, 0.9))),
         'climb': prog_of(lerp(3.0, 4.28, seg(u, 0.05, 0.85)))}.get(nm, 1.0)
    if p > 0: img = draw_track(img, p)
    base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    L = lambda ch: scr(*at(ch))
    def ttag(ch, s_, col=(30, 30, 34), fg=WHITE, ta=None, off=(0, -46)):
        tag(base, L(ch), s_, col, fg=fg, a=(seg(t, ta, ta + 0.4) if ta is not None else 1) * fade(t, a, b + 1), off=off)
    def reach(ch, c0, c1, t0, t1):  # time the drawn line reaches chainage ch
        return lerp(t0, t1, (ch - c0) / (c1 - c0))
    if nm == 'orient':
        al = fade(t, a + 0.8, b + 1)
        tag(base, L(0.0), 'Shadi K Xing', (230, 230, 230), a=al, off=(60, -44))
        pin_label(base, scr(PE, PN), 'KHABRI-1 POST', GREEN, a=al, up=110, maxx=1280)
        info_panel(base, 1300, 130, 580, 'RECOM TR', C_CLB, [('Total new tr length – 4.28 km', True), ('Slope to be achieved – 1:10', True),
            ('Ch 0 at Shadi K Xing → Khabri-1 post', False), ('Terrace · Foothills · Climb with 3x HP', False), ('RL 2 – 153 m', False)], a=fade(t, a + 1.2, b), title_sz=24)
    if nm == 'ter':
        t0, t1 = a + 0.6, a + 0.9 * (b - a)
        ttag(0.0, 'Ch 0 · Shadi K Xing', ta=a + 0.4, off=(70, -44)); ttag(1.0, '1 km', ta=reach(1.0, 0, 1.2, t0, t1))
        info_panel(base, 1300, 130, 580, 'CH 0 – 1.2 KM  ·  TERRACE', C_TER, [('Dozer levelling', True), ('Earth filling (12 in) – 1,365 m³', True),
            ('Gr: silty sand / gravel (terrace)', False), ('Slope ≤ 1:10', False)], a=fade(t, a + 0.4, b))
    if nm == 'foot':
        t0, t1 = a, a + 0.9 * (b - a)
        ttag(2.0, '2 km', ta=reach(2.0, 1.2, 3.0, t0, t1)); ttag(3.0, '3 km', ta=reach(3.0, 1.2, 3.0, t0, t1) - 0.3)
        info_panel(base, 1300, 130, 580, 'CH 1.2 – 3 KM  ·  FOOTHILLS', C_FOOT, [('Excavator cut & fill; slope ≤ 1:10', True), ('Dozer levelling', True),
            ('Gr: silty sand / gravel (foothills)', False)], a=fade(t, a + 0.4, b))
    if nm == 'climb':
        t0, t1 = a + 0.05 * (b - a), a + 0.85 * (b - a)
        for k, (ch, s_) in enumerate(((3.15, 'HP-1  Ch 3.15'), (3.50, 'HP-2  Ch 3.50'), (3.81, 'HP-3  Ch 3.81'))):
            ttag(ch, s_, (250, 205, 60), fg=(30, 30, 30), ta=reach(ch, 3.0, 4.28, t0, t1), off=((-110, -40), (110, 40), (-110, -50))[k])
        ttag(4.0, '4 km', ta=reach(4.0, 3.0, 4.28, t0, t1), off=(90, 40))
        pin_label(base, scr(PE, PN), 'KHABRI-1 POST', GREEN, a=fade(t, a, b + 1), up=120, maxx=1280)
        info_panel(base, 1300, 130, 580, 'CH 3 – 4.28 KM  ·  STEEP APCH', C_CLB, [('Jack hammer cut and fill', True), ('3x bends / hairpins – 3,675 m³', True),
            ('Ridge – hard rock', False), ('Avg 25% gradient (gnd slope 1:4)', False), ('Tr slope 1:10 · RL 153 m at post', False)], a=fade(t, a + 0.4, b))
    if nm == 'post':
        pin_label(base, scr(PE, PN), "KHABRI-1 POST  40'×40'", GREEN, a=fade(t, a - 1, b + 1), up=120, maxx=1280)
        info_panel(base, 1300, 130, 580, "POST  40′ × 40′", (60, 220, 120), [('Pad levelling incl DCB (4′×4′)', True), ('Jack hammer cut (avg) – 10′', False),
            ('POL 2,094 lit · 2 days', False)], a=fade(t, a + 0.4, b))
        photos(base, 1340, 430, fade(t, a + 1.0, b))
    if nm == 'scope':
        pin_label(base, scr(PE, PN), 'KHABRI-1 POST', GREEN, a=fade(t, a - 1, b + 1) * 0.9, up=100, maxx=900)
        tag(base, L(1.0), 'RECOM TR  4.28 km', (255, 140, 0), fg=WHITE, a=fade(t, a - 1, b + 1), off=(-160, -60), sz=20)
        al = fade(t, a + 0.3, b + 2)
        if al > 0:
            Lr = ov(base); x, y, w = 1000, 108, 880; hh = 860
            shadow_box(Lr, (x, y, x + w, y + hh), fill=PANEL + (242,)); d = ImageDraw.Draw(Lr)
            d.text((x + 26, y + 34), 'RECOM TR  ·  SCOPE OF WORK', font=F(28), fill=C_FOOT, anchor='lm')
            d.text((x + 26, y + 68), 'Slope to be achieved – 1:10  ·  Total new tr length – 4.28 km', font=F(18), fill=GOLD, anchor='lm')
            tw = (w - 52 - 32) / 3
            for k, (big, sm) in enumerate((('4.28 km', 'New tr (1:10)'), ('14,941 lit', 'POL (total)'), ('22 days', 'Total'))):
                stat_tile(d, (x + 26 + k * (tw + 16), y + 92, x + 26 + k * (tw + 16) + tw, y + 176), big, sm)
            yy = y + 204
            for hd, items in (('0 – 1.2 km (Terrace)', ['Dozer levelling', 'Earth filling (12 in); 1,365 m³']),
                              ('1.2 – 3 km (Foothills)', ['Excavator cut & fill; slope ≤ 1:10', 'Dozer levelling']),
                              ('3 – 4.28 km (Steep apch)', ['Jack hammer cut and fill; 3x bends / hairpins – 3,675 m³']),
                              ("Pad levelling incl DCB (4'x4')", ['Jack hammer cut (avg) – 10′'])):
                d.text((x + 26, yy), hd, font=F(18), fill=PALE, anchor='lm'); yy += 26
                for s_ in items:
                    d.ellipse((x + 34, yy - 4, x + 42, yy + 4), fill=C_FOOT); d.text((x + 52, yy), s_, font=F(17, 'Regular'), fill=WHITE, anchor='lm'); yy += 25
                yy += 4
            yy += 8; cx = [x + 26, x + 360, x + 470, x + 640, x + 750]
            for c_, s_ in zip(cx, ['Tr const', 'Dozer (hrs)', 'Excav / JH (hrs)', 'POL (lit)', 'Days']): d.text((c_, yy), s_, font=F(17), fill=GOLD, anchor='lm')
            yy += 38
            rows = [('Tr const 4.28 kms', '259', '159 / 120', '12,847', '20'), ("Pad levelling for post const incl DCB (4'x4')", '–', '–', '2,094', '2'), ('TOTAL', '259', '159 / 120', '14,941', '22')]
            for r, row in enumerate(rows):
                last = r == len(rows) - 1
                d.rounded_rectangle((x + 16, yy - 18, x + w - 16, yy + 18), 6, fill=(150, 110, 30, 240) if last else ((30, 40, 70, 242) if r % 2 == 0 else PANEL + (242,)))
                for c_, s_ in zip(cx, row):
                    if c_ == cx[0] and len(s_) > 30: s_ = "Pad levelling incl DCB (4'x4')"
                    d.text((c_, yy), s_, font=F(17, 'Bold' if last else 'Regular'), fill=WHITE, anchor='lm')
                yy += 40
            yy += 6
            d.text((x + 26, yy), 'Total POL incl mov of plt eqpt with QRF / FBT from N Cantt to tr const site', font=F(15, 'Regular'), fill=(210, 215, 225), anchor='lm'); yy += 32
            d.text((x + 26, yy), 'Plt/Eqpt:  1x Dozer  ·  1x Excavator / Jack Hammer (Civ hiring)  ·  2x Dumpers', font=F(17), fill=WHITE, anchor='lm'); yy += 30
            d.text((x + 26, yy), 'Civ hiring rate (Jack Hammer) – 2 Mn / month', font=F(17), fill=PALE, anchor='lm'); yy += 30
            d.text((x + 26, yy), 'Gr strata: silty sand / gravel (foothills & terrace) · ridge – hard rock · RL 2 – 153 m', font=F(15, 'Regular'), fill=(210, 215, 225), anchor='lm')
            alpha_comp(base, Lr, al)
    if nm != 'title':
        header(base, 'KHABRI - I POST - TR CONST', a=seg(t, 5, 5.6))
        if nm not in ('orient', 'scope'): legend(base, legend_items(), a=fade(t, a, b + 1))
        compass(base, az); credit(base, CREDIT)
        if nm not in ('orient', 'scope'):
            m = int(round(p * (len(S) - 1)))
            ser = [(S, RL, (200, 205, 215), 2, 0.6)]
            if m > 0: ser.append((S[:m + 1], RL[:m + 1], COL[:m + 1], 4, 1.0))
            mk = (S[m], RL[m]) if m > 0 else None
            profile(base, ser, mk, f'Ch {S[m]:.2f} km   RL {RL[m]:.0f} m' if m > 0 else '', a=fade(t, a, b + 1), xmax=4.5, ymax=160)
    else:
        Lt = ov(base); al = fade(t, 0, 5.4, 0.6)
        lg = LOGO23.resize((230, 222), Image.LANCZOS); Lt.alpha_composite(lg, (W // 2 - 115, 250))
        shadow_box(Lt, (380, 520, 1540, 604), r=10, fill=NAVY + (245,)); d = ImageDraw.Draw(Lt)
        d.text((W / 2, 563), 'KHABRI - I POST - TR CONST', font=F(46), fill=WHITE, anchor='mm')
        shadow_box(Lt, (520, 622, 1400, 666), r=8, fill=(20, 26, 60, 240)); d = ImageDraw.Draw(Lt)
        d.text((W / 2, 644), 'RECOM TR  ·  3D Flythrough  ·  4.28 km  ·  Slope 1:10  ·  RL 2 → 153 m', font=F(24, 'BoldItalic'), fill=GOLD, anchor='mm')
        alpha_comp(base, Lt, al)
    out = np.asarray(base.convert('RGB')).astype(np.float32) * min(seg(t, 0, 0.6), 1 - seg(t, DUR - 0.8, DUR))
    return out.astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        for tt in sys.argv[2:]: Image.fromarray(frame(float(tt))).save(f'{HERE}/t_{float(tt):05.1f}.jpg', quality=90); print(tt, flush=True)
        sys.exit()
    f0_, f1_ = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    os.makedirs(f'{HERE}/frames', exist_ok=True)
    for f in range(f0_, f1_, st):
        fn = f'{HERE}/frames/f{f:05d}.jpg'
        if os.path.exists(fn): continue
        Image.fromarray(frame(f / FPS)).save(fn, quality=93); print(f, flush=True)
