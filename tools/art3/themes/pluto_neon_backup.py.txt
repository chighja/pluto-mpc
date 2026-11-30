import sys; sys.path.insert(0, "/home/claude/work/art3")
from lib import *
NAME = "Pluto"
STYLE = dict(background="ff0b0814", accent="ff39ff14", text="ffe9e4f7", muted="ff9a8fc0")
NAME_RGB, VAL_RGB = (233, 228, 247), (154, 143, 192)
VIO, MINT, MAG = (150, 90, 255), (60, 255, 150), (236, 80, 200)
def knob(bipolar=False):
    def static(n):
        c = n / 2; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((c - 38 * S, c - 38 * S, c + 38 * S, c + 38 * S), fill=(20, 15, 34, 255), outline=(52, 40, 84, 255), width=int(1.5 * S))
        d.ellipse((c - 54 * S, c - 54 * S, c + 54 * S, c + 54 * S), outline=(36, 28, 60, 255), width=int(5 * S))
        return im
    def dyn(im, n, v):
        c = n / 2; a = -135 + 270 * v; d = ImageDraw.Draw(im); R = 54 * S
        lo, hi = (min(0, a), max(0, a)) if bipolar else (-135, a)
        if hi - lo > 0.3:
            seg = Image.new("RGBA", (n, n), (0, 0, 0, 0)); sd = ImageDraw.Draw(seg)
            for k in range(70):
                t0 = lo + (hi - lo) * k / 70; t1 = lo + (hi - lo) * (k + 1) / 70 + 0.5; col = lerp(VIO, MINT, (t0 + 135) / 270)
                sd.line(arc_pts(c, R, t0, t1, 3), fill=tuple(int(q) for q in col) + (255,), width=int(5 * S))
            gl = seg.filter(ImageFilter.GaussianBlur(2.2 * S)); gl.putalpha(gl.split()[3].point(lambda x: int(x * 0.55)))
            im.alpha_composite(gl); im.alpha_composite(seg)
        ar = math.radians(a); p0, p1 = 14 * S, 32 * S; d = ImageDraw.Draw(im)
        d.line((c + p0 * math.sin(ar), c - p0 * math.cos(ar), c + p1 * math.sin(ar), c - p1 * math.cos(ar)), fill=(240, 236, 255, 255), width=int(3 * S))
        r_ = 1.5 * S
        for q in (p0, p1): qx, qy = c + q * math.sin(ar), c - q * math.cos(ar); d.ellipse((qx - r_, qy - r_, qx + r_, qy + r_), fill=(240, 236, 255, 255))
    return knob_frames(static, dyn)
def fader():
    w, h = FADER_W, FADER_H; out = Image.new("RGBA", (w, h * FRAMES), (0, 0, 0, 0)); top, bot = 20, h - 20
    for fr in range(FRAMES):
        v = fr / (FRAMES - 1); cy = (bot - (bot - top) * v) * S
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w * S / 2
        d.rounded_rectangle((cx - 2.5 * S, top * S, cx + 2.5 * S, bot * S), radius=2.5 * S, fill=(40, 32, 68, 255))
        for k in range(int(cy), int(bot * S), S // 2):
            t = (k / S - top) / (bot - top); col = lerp(MINT, VIO, min(1, max(0, t)))
            d.rounded_rectangle((cx - 2.5 * S, k, cx + 2.5 * S, k + S // 2 + 2), radius=1, fill=tuple(int(q) for q in col) + (255,))
        gl = im.filter(ImageFilter.GaussianBlur(2 * S)); gl.putalpha(gl.split()[3].point(lambda x: int(x * 0.5))); base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.alpha_composite(gl); base.alpha_composite(im); im = base; d = ImageDraw.Draw(im)
        r1 = 11 * S; d.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), fill=(20, 15, 34, 255), outline=(232, 228, 250, 255), width=int(2.4 * S))
        d.ellipse((cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S), fill=MINT + (255,))
        f = font(EXO, 9.5 * S)
        for i, t in ((0, "10"), (5, "5"), (10, "0")): d.text((cx + 30 * S, (top + (bot - top) * i / 10) * S), t, font=f, fill=(154, 143, 192, 255), anchor="mm")
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out
def button(state):
    w, h = BTN_W, BTN_H; on = state == "on"
    im = rrect_grad(60, 34, *(((46, 30, 84), (30, 20, 58)) if on else ((26, 20, 44), (20, 15, 34))), 9, outline=(MINT if on else (62, 50, 98)), ow=1.6, hl=26 if on else 0)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if on:
        g, pad = glow_img(im, MINT, 5, 0.55); out.alpha_composite(g.crop((pad - 8, pad - 8, pad + 68, pad + 42)).resize((w, h)) if False else Image.new("RGBA", (1, 1)))
        gg = Image.new("RGBA", (w, h), (0, 0, 0, 0)); gg.paste(g.crop((pad - 8, pad - 8, pad - 8 + w, pad - 8 + h)), (0, 0)); out.alpha_composite(gg)
    out.alpha_composite(im, ((w - 60) // 2, 11))
    d = ImageDraw.Draw(out); cx = w / 2; cy = 28; r = 4
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(MINT if on else (60, 48, 96)) + (255,)); return out
def seg(state, label):
    on = state == "on"
    im = rrect_grad(SEG_W, SEG_H, *(((70, 44, 130), (48, 28, 100)) if on else ((24, 19, 40), (18, 14, 30))), 10, outline=(VIO if on else (56, 46, 88)), ow=1.4, hl=24 if on else 0)
    d = ImageDraw.Draw(im); f = font(EXO, 15); d.text((SEG_W / 2, SEG_H / 2 + 0.5), label, font=f, fill=MINT if on else (170, 160, 205), anchor="mm"); return im
def bg(titles, used, kinds):
    b = vgrad(W, H, (16, 11, 30), (8, 6, 16)); d = ImageDraw.Draw(b)
    for r in range(4):
        px, py, pw, ph = panel_rect(r)
        if not used[r]: continue
        card = vgrad(pw, ph - 6, (28, 21, 48), (18, 14, 32)); m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 7), radius=16, fill=255)
        card.putalpha(m); b.alpha_composite(card, (px, py + 6)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((px, py + 6, px + pw - 1, py + ph - 1), radius=16, outline=(66, 50, 108, 255), width=1)
        t = text_img(titles[r], EXO, 12, MINT, 0.2); paste(b, t, px + 34, py + 24 - t.height // 2)
        d.rounded_rectangle((px + 18, py + 20, px + 26, py + 28), radius=2, fill=MINT + (255,))
        d.line((px + 40 + t.width, py + 24, px + pw - 20, py + 24), fill=(66, 50, 108, 255), width=1)
    for xx in (30, W - 31): d.line((xx, 40, xx, H - 40), fill=(VIO + (150,)), width=2)
    return b

_bg0 = bg
def bg(titles, used, kinds):
    b = _bg0(titles, used, kinds).convert('RGBA'); small_logo(b, used, (150, 90, 255), 24, (26, 19, 44)); return b
