import sys; sys.path.insert(0, "/home/claude/work/art3")
from lib import *
NAME = "MicroKLONE"
STYLE = dict(background="ff1b1c1f", accent="ffff7a1a", text="ffe8e8ec", muted="ffffb347")
NAME_RGB, VAL_RGB = (226, 228, 232), (255, 179, 71)
ORA = (255, 122, 26); AMB = (255, 179, 71)
def knob(bipolar=False):
    def static(n):
        c = n / 2; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - 30 * S, c - 26 * S, c + 30 * S, c + 36 * S), fill=(0, 0, 0, 130)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S))); d = ImageDraw.Draw(im)
        d.ellipse((c - 31 * S, c - 31 * S, c + 31 * S, c + 31 * S), fill=(10, 10, 12, 255))
        for rr in range(29, 0, -1):                                            # soft rubber dome
            t = rr / 29; col = lerp((70, 72, 80), (28, 29, 34), t); d.ellipse((c - rr * S - 3 * S * (1 - t), c - rr * S - 4 * S * (1 - t), c + rr * S - 3 * S * (1 - t), c + rr * S - 4 * S * (1 - t)), fill=tuple(int(q) for q in col) + (255,))
        d.ellipse((c - 31 * S, c - 31 * S, c + 31 * S, c + 31 * S), outline=(90, 92, 102, 255), width=int(1.2 * S))
        return im
    def dyn(im, n, v):
        c = n / 2; d = ImageDraw.Draw(im); N = 21
        for i in range(N):                                                     # LED ring: dots light up to the value
            a = math.radians(-135 + 270 * i / (N - 1)); x, y = c + 50 * S * math.sin(a), c - 50 * S * math.cos(a)
            t = i / (N - 1); lit = (t <= v + 1e-6) if not bipolar else ((0.5 <= t <= v) or (v <= t <= 0.5))
            r_ = (3.4 if lit else 2.4) * S
            if lit:
                g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 6 * S, y - 6 * S, x + 6 * S, y + 6 * S), fill=ORA + (120,)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3 * S))); d = ImageDraw.Draw(im)
                d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(255, 190, 90, 255))
            else: d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(66, 54, 46, 255))
        a = math.radians(-135 + 270 * v); p0, p1 = 6 * S, 27 * S
        d.line((c + p0 * math.sin(a), c - p0 * math.cos(a), c + p1 * math.sin(a), c - p1 * math.cos(a)), fill=ORA + (255,), width=int(4 * S))
    return knob_frames(static, dyn)
def fader():
    w, h = FADER_W, FADER_H; out = Image.new("RGBA", (w, h * FRAMES), (0, 0, 0, 0)); top, bot = 20, h - 20
    for fr in range(FRAMES):
        v = fr / (FRAMES - 1); cy = (bot - (bot - top) * v) * S
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w * S / 2
        d.rounded_rectangle((cx - 5 * S, 8 * S, cx + 5 * S, (h - 8) * S), radius=5 * S, fill=(6, 6, 8, 255), outline=(60, 62, 70, 255), width=int(1 * S))
        for i in range(11):                                                    # LED ticks light up below the cap
            y = (top + (bot - top) * i / 10) * S; lit = y >= cy - 1
            for sg in (-1, 1): d.ellipse((cx + sg * 17 * S - 2 * S, y - 2 * S, cx + sg * 17 * S + 2 * S, y + 2 * S), fill=((255, 170, 70, 255) if lit else (62, 52, 46, 255)))
        cw, ch = 36 * S, 22 * S; x0, y0 = cx - cw / 2, cy - ch / 2
        d.rounded_rectangle((x0 + S, y0 + 3 * S, x0 + cw + S, y0 + ch + 3 * S), radius=4 * S, fill=(0, 0, 0, 140))
        cap = Image.new("RGBA", (int(cw), int(ch)), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        for yy in range(int(ch)): cd.line((0, yy, cw, yy), fill=tuple(int(q) for q in lerp((84, 86, 94), (30, 31, 36), yy / ch)) + (255,))
        m = Image.new("L", cap.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=4 * S, fill=255); cap.putalpha(m); im.alpha_composite(cap, (int(x0), int(y0))); d = ImageDraw.Draw(im)
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=4 * S, outline=(12, 12, 14, 255), width=int(1.2 * S)); d.line((x0 + 4 * S, cy, x0 + cw - 4 * S, cy), fill=ORA + (255,), width=int(2.6 * S))
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out
def button(state):                                                           # backlit square pad
    w, h = BTN_W, BTN_H; on = state == "on"
    pad = rrect_grad(52, 40, *(((255, 170, 70), (232, 90, 12)) if on else ((50, 44, 42), (30, 27, 27))), 7, outline=((255, 222, 150) if on else (84, 80, 80)), ow=1.4, hl=90 if on else 20)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if on:
        g, p = glow_img(pad, ORA, 6, 0.6); gg = g.crop((p - 12, p - 8, p - 12 + w, p - 8 + h)); out.alpha_composite(gg)
    out.alpha_composite(pad, ((w - 52) // 2, 10)); return out
def seg(state, label):
    on = state == "on"
    im = rrect_grad(SEG_W, SEG_H, *(((255, 170, 70), (232, 90, 12)) if on else ((50, 44, 42), (30, 27, 27))), 7, outline=((255, 222, 150) if on else (84, 80, 80)), ow=1.4, hl=80 if on else 20)
    d = ImageDraw.Draw(im); f = font(EXO, 15); d.text((SEG_W / 2, SEG_H / 2 + 0.5), label, font=f, fill=(32, 12, 2) if on else (226, 228, 232), anchor="mm"); return im
def bg(titles, used, kinds):
    b = brushed(W, H, (27, 28, 31), 3, 6); d = ImageDraw.Draw(b)
    for r in range(4):
        px, py, pw, ph = panel_rect(r)
        if not used[r]: continue
        body = vgrad(pw, ph, (36, 37, 41), (28, 29, 32)); m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=8, fill=255); body.putalpha(m); b.alpha_composite(body, (px, py)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((px, py, px + pw - 1, py + ph - 1), radius=8, outline=(64, 66, 74, 255), width=1)
        d.rounded_rectangle((px, py, px + pw - 1, py + 28), radius=8, fill=ORA + (255,)); d.rectangle((px, py + 14, px + pw - 1, py + 28), fill=ORA + (255,))
        t = text_img(titles[r], EXO, 12.5, (22, 10, 2), 0.2); paste(b, t, px + 16, py + 14 - t.height // 2 + 1)
        sx0 = px + 16
        for c in range(4):                                                   # LCD windows behind each knob/fader value
            idx = r * 4 + c
            if kinds[idx] in ("knob", "fader"):
                sx, sy = slot_xy(r, c); wx, wy = sx + 20, sy + VALUE_Y - 1
                d.rounded_rectangle((wx, wy, wx + SLOT_W - 40, wy + 24), radius=4, fill=(8, 8, 9, 255), outline=(70, 72, 80, 255), width=1)
                d.line((wx + 3, wy + 1, wx + SLOT_W - 43, wy + 1), fill=(255, 255, 255, 18))
    for xx in (0, W - 44):
        cap = brushed(44, H, (150, 152, 158), 7, 9); b.alpha_composite(cap, (xx, 0)); d = ImageDraw.Draw(b)
        d.rectangle((xx + (42 if xx == 0 else 0), 0, xx + (43 if xx == 0 else 1), H), fill=(20, 20, 22, 255))
    side_badge(b, "MICROKLONE", EXO, ORA, (255, 150, 60), (14, 14, 16), ORA, 12, 0.2)
    return b

_bg0 = bg
def bg(titles, used, kinds):
    b = _bg0(titles, used, kinds).convert('RGBA'); small_logo(b, used, (22, 10, 2), 14, None); return b
