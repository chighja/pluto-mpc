import sys; sys.path.insert(0, "/home/claude/work/art3")
from lib import *
NAME = "Sprocket"
STYLE = dict(background="fffcf4d9", accent="fffb141b", text="ff3a1e14", muted="ff8a5e48")
NAME_RGB, VAL_RGB = (58, 30, 20), (138, 94, 72)
CREAM = (252, 244, 217); PAPER = (255, 250, 232); INK = (58, 30, 20)
RED, ORG, YEL = (251, 20, 27), (252, 125, 1), (253, 206, 3)
TABS = [RED, ORG, YEL, (36, 150, 140)]
def knob(bipolar=False):
    def static(n):
        c = n / 2; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - 38 * S, c - 34 * S, c + 38 * S, c + 42 * S), fill=(60, 30, 20, 70))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S))); d = ImageDraw.Draw(im)
        d.ellipse((c - 52 * S, c - 52 * S, c + 52 * S, c + 52 * S), outline=(224, 206, 170, 255), width=int(7 * S))     # value track
        for i in range(11):
            a = math.radians(-135 + 270 * i / 10); ra, rb = 56 * S, 61 * S
            d.line((c + ra * math.sin(a), c - ra * math.cos(a), c + rb * math.sin(a), c - rb * math.cos(a)), fill=INK + (255,), width=int(1.8 * S))
        for rr, col in ((38, INK), (34.5, (122, 66, 44)), (33, (236, 216, 176))):                                          # chunky body
            d.ellipse((c - rr * S, c - rr * S, c + rr * S, c + rr * S), fill=col + (255,))
        d.ellipse((c - 20 * S, c - 20 * S, c + 20 * S, c + 20 * S), fill=(244, 228, 190, 255), outline=(190, 150, 110, 255), width=int(1.2 * S))
        return im
    def dyn(im, n, v):
        c = n / 2; a = -135 + 270 * v; d = ImageDraw.Draw(im)
        lo, hi = (min(0, a), max(0, a)) if bipolar else (-135, a)
        if hi - lo > 0.3:
            for k in range(60):
                t0 = lo + (hi - lo) * k / 60; t1 = lo + (hi - lo) * (k + 1) / 60 + 0.4
                col = lerp(RED, YEL, ((t0 + 135) / 270)); pts = arc_pts(c, 52 * S, t0, t1, 4)
                d.line(pts, fill=tuple(int(q) for q in col) + (255,), width=int(7 * S))
        p0, p1 = 6 * S, 30 * S; ar = math.radians(a)
        d.line((c + p0 * math.sin(ar), c - p0 * math.cos(ar), c + p1 * math.sin(ar), c - p1 * math.cos(ar)), fill=RED + (255,), width=int(4.6 * S))
        for q in (p0, p1):
            qx, qy = c + q * math.sin(ar), c - q * math.cos(ar); r_ = 2.3 * S; d.ellipse((qx - r_, qy - r_, qx + r_, qy + r_), fill=RED + (255,))
    return knob_frames(static, dyn)
def fader():
    w, h = FADER_W, FADER_H; out = Image.new("RGBA", (w, h * FRAMES), (0, 0, 0, 0)); top, bot = 20, h - 20
    for fr in range(FRAMES):
        v = fr / (FRAMES - 1); cy = (bot - (bot - top) * v) * S
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w * S / 2
        d.rounded_rectangle((cx - 5 * S, 8 * S, cx + 5 * S, (h - 8) * S), radius=5 * S, fill=(224, 206, 170, 255))
        fy = cy
        for k in range(int(fy), int((h - 8) * S), S // 2):
            t = (k - top * S) / ((bot - top) * S); col = lerp(RED, YEL, 1 - min(1, max(0, t)))
            d.rounded_rectangle((cx - 5 * S, k, cx + 5 * S, k + S // 2 + 2), radius=1, fill=tuple(int(q) for q in col) + (255,))
        for i in range(11):
            y = (top + (bot - top) * i / 10) * S; long_ = i % 5 == 0
            for sg in (-1, 1): d.line((cx + sg * 12 * S, y, cx + sg * (22 if long_ else 17) * S, y), fill=INK + (255,), width=int(1.6 * S))
        f = font(EXO, 10 * S)
        for i, t in ((0, "10"), (5, "5"), (10, "0")): d.text((cx + 38 * S, (top + (bot - top) * i / 10) * S), t, font=f, fill=INK + (255,), anchor="mm")
        cw, ch = 40 * S, 24 * S; x0, y0 = cx - cw / 2, cy - ch / 2
        d.rounded_rectangle((x0 + S, y0 + 3 * S, x0 + cw + S, y0 + ch + 3 * S), radius=8 * S, fill=(60, 30, 20, 90))
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=8 * S, fill=(250, 236, 200, 255), outline=INK + (255,), width=int(2 * S))
        d.line((x0 + 8 * S, cy, x0 + cw - 8 * S, cy), fill=RED + (255,), width=int(3 * S))
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out
def button(state):
    w, h = BTN_W, BTN_H; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy, R = w / 2 * S, 28 * S, 21 * S
    d.ellipse((cx - R - 2 * S, cy - R + 2 * S, cx + R + 2 * S, cy + R + 4 * S), fill=(60, 30, 20, 90))
    d.ellipse((cx - R - 3 * S, cy - R - 3 * S, cx + R + 3 * S, cy + R + 3 * S), fill=INK + (255,))
    if state == "on":
        for k in range(20):
            t = k / 19; rr = R * (1 - t * 0.85); col = lerp((196, 8, 14), (255, 120, 90), t); d.ellipse((cx - rr, cy - rr - 2 * S * t, cx + rr, cy + rr - 2 * S * t), fill=tuple(int(q) for q in col) + (255,))
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((cx - R - 5 * S, cy - R - 5 * S, cx + R + 5 * S, cy + R + 5 * S), fill=(255, 60, 40, 90))
        im2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); im2.alpha_composite(g.filter(ImageFilter.GaussianBlur(5 * S))); im2.alpha_composite(im); im = im2
    else:
        for k in range(20):
            t = k / 19; rr = R * (1 - t * 0.85); col = lerp((98, 40, 30), (150, 78, 60), t); d.ellipse((cx - rr, cy - rr - 2 * S * t, cx + rr, cy + rr - 2 * S * t), fill=tuple(int(q) for q in col) + (255,))
    return im.resize((w, h), Image.LANCZOS)
def seg(state, label):
    on = state == "on"
    im = rrect_grad(SEG_W, SEG_H, *(((255, 90, 40), (230, 30, 24)) if on else ((255, 250, 232), (240, 226, 190))), 16, outline=INK, ow=2, hl=60 if on else 0)
    d = ImageDraw.Draw(im); f = font(EXO, 15); d.text((SEG_W / 2, SEG_H / 2 + 0.5), label, font=f, fill=(255, 248, 232) if on else INK, anchor="mm"); return im
def bg(titles, used, kinds):
    b = Image.new("RGBA", (W, H), CREAM + (255,)); rng = np.random.default_rng(3)
    nz = (rng.normal(size=(H, W)) * 2.2).astype(np.float32); a = np.array(b).astype(np.float32); a[:, :, :3] += nz[:, :, None]; b = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")
    d = ImageDraw.Draw(b)
    for r in range(4):
        px, py, pw, ph = panel_rect(r)
        if not used[r]: continue
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((px + 3, py + 15, px + pw + 3, py + ph + 5), radius=18, fill=(60, 30, 20, 60)); b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(b)
        d.rounded_rectangle((px, py + 8, px + pw, py + ph), radius=18, fill=PAPER + (255,), outline=INK + (255,), width=3)
        tcol = TABS[r]; t = text_img(titles[r], EXO, 13, (255, 248, 232), 0.12); tw = t.width + 40
        d.rounded_rectangle((px + 18, py - 4, px + 18 + tw, py + 26), radius=15, fill=tcol + (255,), outline=INK + (255,), width=3)
        paste(b, t, px + 18 + 20, py + 11 - t.height // 2 + 1)
        for k, col in enumerate((RED, ORG, YEL)): d.rounded_rectangle((px + 26, py + ph - 14 + k * 3 - 1, px + pw - 26, py + ph - 12 + k * 3), radius=1, fill=col + (255,))
    for xx in (0, W - 30):
        for k, col in enumerate((RED, ORG, YEL)): d.rectangle((xx + (0 if xx == 0 else 18) + (k * 9 if xx == 0 else k * 3), 0, xx + (8 if xx == 0 else 26) + (k * 9 if xx == 0 else k * 3), H), fill=col + (255,)) if False else None
    for k, col in enumerate((RED, ORG, YEL)):
        d.rectangle((6 + k * 11, 0, 14 + k * 11, H), fill=col + (255,)); d.rectangle((W - 38 + k * 11, 0, W - 30 + k * 11, H), fill=col + (255,))
    lg = None
    return b

_bg0 = bg
def bg(titles, used, kinds):
    b = _bg0(titles, used, kinds).convert('RGBA'); small_logo(b, used, (58, 30, 20), 8, (255, 250, 232)); return b
