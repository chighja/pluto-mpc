import sys; sys.path.insert(0, "/home/claude/work/art3")
from lib import *
# Pluto, dressed like a Roland Jupiter-8: charcoal brushed panel, wood end cheeks, white legends,
# coloured section rules, black knobs with a white pointer, slim black slider caps, red LED buttons.
NAME = "Pluto"
STYLE = dict(background="ff26262a", accent="ffff8c28", text="fff0f0f2", muted="ffa8a8b0")
NAME_RGB, VAL_RGB = (240, 240, 242), (168, 168, 176)
ORG, YEL, BLU, RED = (255, 140, 40), (250, 205, 70), (96, 168, 232), (232, 72, 60)
ROWCOL = [ORG, YEL, BLU, RED]
LED = (255, 52, 40)
def knob(bipolar=False):
    def static(n):
        c = n / 2; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        # scale ticks (11 marks over the sweep)
        for k in range(11):
            a = math.radians(-135 + 270 * k / 10); r0, r1 = 58 * S, (64 if k in (0, 5, 10) else 62) * S
            d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)), fill=(226, 226, 230, 255), width=int(1.4 * S))
        # skirt with knurling
        d.ellipse((c - 44 * S, c - 44 * S, c + 44 * S, c + 44 * S), fill=(14, 14, 16, 255), outline=(78, 78, 84, 255), width=int(1.2 * S))
        for k in range(48):
            a = math.radians(k * 7.5); r0, r1 = 40 * S, 43.4 * S
            d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)), fill=(44, 44, 48, 255), width=int(1.1 * S))
        # cap: vertical gradient disc
        cap = Image.new("RGBA", (n, n), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        for i in range(36, 0, -1):
            t = 1 - i / 36; col = lerp((26, 26, 29), (58, 58, 63), t)
            cd.ellipse((c - i * S, c - i * S - (36 - i) * 0.25 * S, c + i * S, c + i * S - (36 - i) * 0.25 * S), fill=tuple(int(q) for q in col) + (255,))
        cd.ellipse((c - 36 * S, c - 36 * S, c + 36 * S, c + 36 * S), outline=(96, 96, 102, 255), width=int(1.0 * S))
        im.alpha_composite(cap)
        sp = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sp).ellipse((c - 22 * S, c - 31 * S, c + 6 * S, c - 15 * S), fill=(255, 255, 255, 34))
        im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(5 * S)))
        return im
    def dyn(im, n, v):
        c = n / 2; a = -135 + 270 * v; d = ImageDraw.Draw(im); R = 52 * S
        lo, hi = (min(0, a), max(0, a)) if bipolar else (-135, a)
        if hi - lo > 0.3:
            d.line(arc_pts(c, R, lo, hi, 80), fill=ORG + (255,), width=int(3.2 * S), joint="curve")
        ar = math.radians(a); p0, p1 = 10 * S, 33 * S
        d.line((c + p0 * math.sin(ar), c - p0 * math.cos(ar), c + p1 * math.sin(ar), c - p1 * math.cos(ar)), fill=(250, 250, 252, 255), width=int(3.4 * S))
    return knob_frames(static, dyn)
def fader():
    w, h = FADER_W, FADER_H; out = Image.new("RGBA", (w, h * FRAMES), (0, 0, 0, 0)); top, bot = 20, h - 20
    for fr in range(FRAMES):
        v = fr / (FRAMES - 1); cy = (bot - (bot - top) * v) * S
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w * S / 2
        d.rounded_rectangle((cx - 3 * S, top * S, cx + 3 * S, bot * S), radius=2 * S, fill=(10, 10, 12, 255), outline=(84, 84, 90, 255), width=int(0.9 * S))
        d.rounded_rectangle((cx - 1.2 * S, cy, cx + 1.2 * S, bot * S), radius=1 * S, fill=ORG + (255,))
        f = font(EXO, 9.5 * S)
        for i, t in ((0, "10"), (5, "5"), (10, "0")):
            yy = (top + (bot - top) * i / 10) * S
            d.line((cx + 12 * S, yy, cx + 19 * S, yy), fill=(226, 226, 230, 255), width=int(1.2 * S))
            d.text((cx + 31 * S, yy), t, font=f, fill=(190, 190, 196, 255), anchor="mm")
        cw, ch = 13 * S, 17 * S
        cap = Image.new("RGBA", im.size, (0, 0, 0, 0)); cdr = ImageDraw.Draw(cap)
        for yy in range(int(cy - ch), int(cy + ch)):
            t = (yy - (cy - ch)) / (2 * ch); col = lerp((70, 70, 75), (14, 14, 16), t)
            cdr.line((cx - cw, yy, cx + cw, yy), fill=tuple(int(q) for q in col) + (255,))
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((cx - cw, cy - ch, cx + cw, cy + ch), radius=3 * S, fill=255)
        cap.putalpha(Image.composite(cap.split()[3], Image.new("L", im.size, 0), m)); im.alpha_composite(cap); d = ImageDraw.Draw(im)
        d.rounded_rectangle((cx - cw, cy - ch, cx + cw, cy + ch), radius=3 * S, outline=(112, 112, 118, 255), width=int(1.0 * S))
        d.line((cx - cw + 3 * S, cy, cx + cw - 3 * S, cy), fill=(250, 250, 252, 255), width=int(2.4 * S))
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out
def button(state):
    w, h = BTN_W, BTN_H; on = state == "on"
    im = rrect_grad(60, 34, (84, 84, 90), (50, 50, 55), 5, outline=(120, 120, 126), ow=1.2, hl=30)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(im, ((w - 60) // 2, 11))
    d = ImageDraw.Draw(out); cx = w / 2; cy = 28
    if on:
        led = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); ImageDraw.Draw(led).ellipse((6, 6, 18, 18), fill=LED + (255,))
        g, pad = glow_img(led, LED, 3, 0.8); out.alpha_composite(g, (int(cx) - 12 - pad, int(cy) - 12 - pad)) if False else None
        gl = led.filter(ImageFilter.GaussianBlur(4)); out.alpha_composite(gl, (int(cx) - 12, int(cy) - 12))
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 92, 78, 255), outline=(255, 190, 180, 255), width=1)
    else:
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(66, 20, 20, 255), outline=(30, 10, 10, 255), width=1)
    return out
def seg(state, label):
    on = state == "on"
    im = rrect_grad(SEG_W, SEG_H, *(((132, 74, 26), (96, 50, 16)) if on else ((62, 62, 67), (44, 44, 49))), 5, outline=(ORG if on else (112, 112, 118)), ow=1.3, hl=26 if on else 18)
    d = ImageDraw.Draw(im); f = font(EXO, 15); d.text((SEG_W / 2, SEG_H / 2 + 0.5), label, font=f, fill=(255, 214, 150) if on else (206, 206, 212), anchor="mm"); return im
def bg(titles, used, kinds):
    b = brushed(W, H, (48, 48, 52), var=2.6, seed=11)
    b.alpha_composite(vgrad(W, H, (255, 255, 255), (0, 0, 0), 0) if False else Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    shade = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(shade)
    for yy in range(H): sd.line((0, yy, W, yy), fill=(0, 0, 0, int(46 * yy / H)))
    b.alpha_composite(shade)
    d = ImageDraw.Draw(b)
    for r in range(4):
        px, py, pw, ph = panel_rect(r)
        if not used[r]: continue
        card = Image.new("RGBA", (pw, ph - 6), (20, 20, 23, 120)); m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 7), radius=7, fill=255)
        card.putalpha(Image.composite(card.split()[3], Image.new("L", card.size, 0), m)); b.alpha_composite(card, (px, py + 6)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((px, py + 6, px + pw - 1, py + ph - 1), radius=7, outline=(150, 150, 158, 255), width=1)
        col = ROWCOL[r % 4]
        t = text_img(titles[r], EXO, 12, (244, 244, 246), 0.22); ty = py + 24
        d.rectangle((px + 14, ty - 5, px + 36, ty + 5), fill=col + (255,))
        paste(b, t, px + 44, ty - t.height // 2)
        d.line((px + 52 + t.width, ty, px + pw - 14, ty), fill=col + (255,), width=2)
    wl = wood(44, H, 7, (52, 28, 14), (142, 86, 44)); wr = wood(44, H, 19, (52, 28, 14), (142, 86, 44), flip=True)
    b.alpha_composite(wl, (0, 0)); b.alpha_composite(wr, (W - 44, 0))
    d = ImageDraw.Draw(b)
    d.line((44, 0, 44, H), fill=(10, 10, 12, 255), width=2); d.line((W - 45, 0, W - 45, H), fill=(10, 10, 12, 255), width=2)
    d.line((46, 0, 46, H), fill=(92, 92, 98, 255), width=1); d.line((W - 47, 0, W - 47, H), fill=(92, 92, 98, 255), width=1)
    small_logo(b, used, (236, 236, 240), 24, (32, 32, 36))
    return b
