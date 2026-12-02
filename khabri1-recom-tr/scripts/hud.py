"""HUD primitives matching the Khabri1_Track_3D_Final look (navy bars, dark rounded panels, Liberation Sans)."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/usr/share/fonts/truetype/liberation/LiberationSans-'
_fc = {}
def F(sz, w='Bold'):
    k = (int(sz), w)
    if k not in _fc: _fc[k] = ImageFont.truetype(f'{FD}{w}.ttf', int(sz))
    return _fc[k]

NAVY = (16, 38, 98); PANEL = (16, 24, 52); GOLD = (250, 196, 40); PALE = (245, 214, 140); WHITE = (255, 255, 255)
C_CHW = (225, 35, 40); C_EX = (255, 200, 20); C_NEW1 = (240, 55, 60); C_ROCK = (240, 70, 240); C_OPT2 = (0, 214, 245); C_HP2 = (0, 214, 245)
GREEN = (22, 128, 64); TEAL = (24, 120, 160)
ASSET = '/tmp/claude-0/-home-user-Aftab-Machine/20b5c4d3-4b8c-52f0-8abc-002f4ef83d60/scratchpad/nr/skills/recce-track-flythrough/khabri1/assets/'
LOGO44 = Image.open(ASSET + 'logo_44div.png').convert('RGBA'); LOGO23 = Image.open('/home/user/khabri/opt2/logo_23ks_t.png').convert('RGBA')


def ov(base):
    return Image.new('RGBA', base.size, (0, 0, 0, 0))


def alpha_comp(base, layer, a=1.0):
    if a <= 0: return
    if a < 1:
        r, g, b, al = layer.split(); al = al.point(lambda v: int(v * a)); layer = Image.merge('RGBA', (r, g, b, al))
    base.alpha_composite(layer)


def shadow_box(L, box, r=14, fill=PANEL + (232,), outline=None, width=2, blur=10):
    x0, y0, x1, y1 = box
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 4, y0 + 6, x1 + 4, y1 + 8), r, fill=(0, 0, 0, 110))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(L).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def header(base, text, a=1.0):
    L = ov(base); W = base.size[0]
    shadow_box(L, (100, 22, W - 100, 88), r=12, fill=NAVY + (240,), outline=(60, 90, 160, 160), width=1, blur=6)
    d = ImageDraw.Draw(L); d.text((W / 2, 56), text, font=F(37), fill=WHITE, anchor='mm')
    # 44 Div badge (left, round) and 23 KS crest (right)
    b = Image.new('RGBA', (62, 62), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.ellipse((0, 0, 61, 61), fill=(20, 20, 24, 255), outline=(230, 230, 230, 255), width=2)
    lg = LOGO44.resize((50, 49), Image.LANCZOS); b.alpha_composite(lg, (6, 6)); L.alpha_composite(b, (28, 24))
    lg = LOGO23.resize((62, 60), Image.LANCZOS); L.alpha_composite(lg, (W - 88, 25))
    alpha_comp(base, L, a)


def credit(base, s):
    d = ImageDraw.Draw(base); W, H = base.size
    d.text((W - 130, H - 18), s, font=F(13, 'Regular'), fill=(235, 235, 235, 200), anchor='rs')


def info_panel(base, x, y, w, title, col, lines, a=1.0, title_sz=25, line_sz=20.5, gap=34):
    """lines: list of (text, highlight bool)"""
    if a <= 0: return
    L = ov(base); h = 70 + gap * len(lines) + 10
    shadow_box(L, (x, y, x + w, y + h), fill=PANEL + (238,))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((x + 18, y + 22, x + 32, y + 36), 3, fill=col)
    d.text((x + 42, y + 29), title, font=F(title_sz), fill=col, anchor='lm')
    for k, (t, hi) in enumerate(lines):
        d.text((x + 24, y + 72 + gap * k), t, font=F(line_sz, 'Bold' if hi else 'Regular'), fill=PALE if hi else (236, 238, 244), anchor='lm')
    alpha_comp(base, L, a)
    return h


def tag(base, xy, text, bg, fg=(30, 30, 30), off=(0, -46), a=1.0, sz=19, dot=True, lead=(255, 255, 255)):
    if a <= 0 or xy is None: return
    L = ov(base); d = ImageDraw.Draw(L); x, y = xy; tx, ty = x + off[0], y + off[1]
    f = F(sz); w = d.textlength(text, font=f); bw, bh = w + 24, sz + 18
    d.line((x, y, tx, ty + (bh / 2 if off[1] < 0 else -bh / 2)), fill=lead + (230,), width=2)
    shadow_box(L, (tx - bw / 2, ty - bh / 2, tx + bw / 2, ty + bh / 2), r=7, fill=bg + (240,), blur=5)
    d = ImageDraw.Draw(L); d.text((tx, ty + 1), text, font=f, fill=fg, anchor='mm')
    if dot: d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE + (255,), outline=(40, 40, 40, 255), width=2)
    alpha_comp(base, L, a)


def pin_label(base, xy, text, bg, a=1.0, up=95, sz=25, maxx=1880, minx=40):
    if a <= 0 or xy is None: return
    L = ov(base); d = ImageDraw.Draw(L); x, y = xy
    f = F(sz); w = d.textlength(text, font=f); bw, bh = w + 26, sz + 20
    cx = min(max(x, minx + bw / 2), maxx - bw / 2); top = max(y - up, 100 + bh)
    d.line((x, y, cx, top), fill=(255, 255, 255, 235), width=2)
    shadow_box(L, (cx - bw / 2, top - bh, cx + bw / 2, top), r=6, fill=bg + (245,), blur=5)
    d = ImageDraw.Draw(L); d.text((cx, top - bh / 2), text, font=f, fill=WHITE, anchor='mm')
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(80, 230, 120, 255) if bg == GREEN else (40, 220, 245, 255), outline=(30, 30, 30, 255), width=2)
    alpha_comp(base, L, a)


def legend(base, items, a=1.0):
    if a <= 0: return
    L = ov(base); d = ImageDraw.Draw(L); f = F(18, 'Regular')
    ws = [d.textlength(t, font=f) + 70 for t, _ in items]; W = sum(ws) + 20; x0 = 660; y0 = 990
    shadow_box(L, (x0, y0, x0 + W, y0 + 52), r=10, fill=PANEL + (235,))
    d = ImageDraw.Draw(L); x = x0 + 22
    for (t, c), w in zip(items, ws):
        d.rounded_rectangle((x, y0 + 21, x + 36, y0 + 31), 5, fill=c); d.text((x + 46, y0 + 26), t, font=f, fill=WHITE, anchor='lm'); x += w
    alpha_comp(base, L, a)


def compass(base, heading_deg, a=1.0):
    L = ov(base); d = ImageDraw.Draw(L); x, y, r = 1840, 990, 37
    d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 30, 60, 235), outline=(255, 255, 255, 220), width=2)
    ang = math.radians(-heading_deg)
    ux, uy = math.sin(ang), -math.cos(ang); px, py = -uy, ux
    tip = (x + ux * r * 0.8, y + uy * r * 0.8); tail = (x - ux * r * 0.8, y - uy * r * 0.8)
    d.polygon([tip, (x + px * 9, y + py * 9), (x - px * 9, y - py * 9)], fill=(230, 40, 40, 255))
    d.polygon([tail, (x + px * 9, y + py * 9), (x - px * 9, y - py * 9)], fill=(240, 240, 240, 255))
    d.text((x + ux * (r + 14), y + uy * (r + 14)), 'N', font=F(17), fill=WHITE, anchor='mm')
    alpha_comp(base, L, a)


def profile(base, series, marker=None, head='', a=1.0, xmax=6.0, ymax=140):
    """series: list of (ch_km array, rl array, color array (n,3) or tuple, width, alpha)"""
    if a <= 0: return
    L = ov(base); x0, y0, x1, y1 = 40, 790, 640, 1040
    shadow_box(L, (x0, y0, x1, y1), fill=PANEL + (236,))
    d = ImageDraw.Draw(L)
    d.text((x0 + 20, y0 + 24), 'ELEVATION PROFILE', font=F(17), fill=GOLD, anchor='lm')
    d.text((x1 - 20, y0 + 24), head, font=F(17), fill=WHITE, anchor='rm')
    gx0, gx1, gy0, gy1 = x0 + 60, x1 - 25, y1 - 45, y0 + 62
    X = lambda c: gx0 + (gx1 - gx0) * c / xmax; Y = lambda z: gy0 - (gy0 - gy1) * z / ymax
    for zz in (0, 40, 80, 120):
        d.line((gx0, Y(zz), gx1, Y(zz)), fill=(255, 255, 255, 40)); d.text((gx0 - 10, Y(zz)), str(zz), font=F(13, 'Regular'), fill=(220, 220, 230), anchor='rm')
    d.text((gx0 - 28, Y(80) + 12), 'RL m', font=F(11, 'Regular'), fill=(200, 200, 210), anchor='mm')
    for c in range(0, int(xmax) + 1):
        d.text((X(c), gy0 + 14), str(c), font=F(13, 'Regular'), fill=(220, 220, 230), anchor='mm')
    d.text(((gx0 + gx1) / 2, gy0 + 34), 'Ch (km)', font=F(12, 'Regular'), fill=(200, 200, 210), anchor='mm')
    for ch, rl, col, w, al in series:
        pts = [(X(c), Y(z)) for c, z in zip(ch, rl)]
        if isinstance(col, tuple):
            d.line(pts, fill=col + (int(255 * al),), width=w, joint='curve')
        else:
            for k in range(len(pts) - 1): d.line((pts[k], pts[k + 1]), fill=tuple(int(v) for v in col[k]) + (int(255 * al),), width=w)
    if marker:
        c, z = marker; d.ellipse((X(c) - 8, Y(z) - 8, X(c) + 8, Y(z) + 8), fill=(255, 245, 200, 255), outline=(240, 180, 40, 255), width=3)
    alpha_comp(base, L, a)


def table_panel(base, x, y, w, title, cols, rows, col_x, a=1.0, hl_last=False, head_cols=None, sub=None, foot=None, rowh=44):
    if a <= 0: return
    L = ov(base); h = 90 + (40 if sub else 0) + rowh * (len(rows) + 1) + (len(foot) * 32 + 10 if foot else 0) + 10
    shadow_box(L, (x, y, x + w, y + h), fill=PANEL + (240,))
    d = ImageDraw.Draw(L); yy = y + 36
    d.text((x + 26, yy), title, font=F(26), fill=GOLD, anchor='lm'); yy += 34
    if sub: d.text((x + 26, yy), sub, font=F(18), fill=GOLD, anchor='lm'); yy += 34
    for k, (c, cx) in enumerate(zip(cols, col_x)):
        if head_cols and head_cols[k]:
            bg = head_cols[k]; tw = (col_x[k + 1] - cx - 10) if k + 1 < len(col_x) else (x + w - cx - 10)
            d.rounded_rectangle((cx - 10, yy, cx - 10 + tw, yy + 34), 7, fill=bg + (255,))
        d.text((cx, yy + 17), c, font=F(18), fill=WHITE if head_cols and head_cols[k] else GOLD, anchor='lm')
    yy += rowh
    for r, row in enumerate(rows):
        last = hl_last and r == len(rows) - 1
        if last: d.rounded_rectangle((x + 16, yy - 4, x + w - 16, yy + rowh - 8), 6, fill=(150, 110, 30, 230))
        elif r % 2 == 0: d.rectangle((x + 16, yy - 4, x + w - 16, yy + rowh - 8), fill=(30, 40, 70, 242))
        for k, (v, cx) in enumerate(zip(row, col_x)):
            bold = last or k == 0 or (isinstance(v, tuple))
            txt = v[0] if isinstance(v, tuple) else v
            col = PALE if (isinstance(v, tuple) and v[1]) else WHITE
            d.text((cx, yy + rowh / 2 - 6), txt, font=F(18, 'Bold' if bold else 'Regular'), fill=col if not last else WHITE, anchor='lm')
        yy += rowh
    if foot:
        yy += 6
        for t, hi in foot:
            d.text((x + 26, yy + 12), t, font=F(18 if hi else 16, 'Bold' if hi else 'Regular'), fill=PALE if hi == 2 else (WHITE if hi else (215, 220, 230)), anchor='lm'); yy += 32
    alpha_comp(base, L, a)
    return h


def stat_tile(d, box, big, small):
    d.rounded_rectangle(box, 8, fill=(40, 60, 110, 200))
    d.text((box[0] + 18, box[1] + 30), big, font=F(38), fill=WHITE, anchor='lm')
    d.text((box[0] + 18, box[1] + 66), small, font=F(16, 'Regular'), fill=(220, 225, 235), anchor='lm')
