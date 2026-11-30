import sys; sys.path.insert(0, "/home/claude/work/art3")
from lib import *
NAME = "Druid"
STYLE = dict(background="ffc3c7cd", accent="ff0a6edc", text="ff10141f", muted="ff4a566e")
NAME_RGB, VAL_RGB = (16, 20, 31), (74, 86, 110)
INK = (16, 20, 31); NAVY = (14, 40, 92); BLUE = (20, 120, 230)
def knob(bipolar=False):
    def static(n):
        c = n / 2; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - 36 * S, c - 32 * S, c + 36 * S, c + 42 * S), fill=(0, 0, 0, 90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3.5 * S))); d = ImageDraw.Draw(im)
        for i in range(41):
            a = math.radians(-135 + 270 * i / 40); major = i % 4 == 0; ra, rb = (47 if major else 48.5) * S, (53 if major else 51) * S
            d.line((c + ra * math.sin(a), c - ra * math.cos(a), c + rb * math.sin(a), c - rb * math.cos(a)), fill=INK + (255,), width=int((1.7 if major else 1.1) * S))
        f = font(EXO, 10.5 * S)
        for i in range(11): a = math.radians(-135 + 270 * i / 10); d.text((c + 59.5 * S * math.sin(a), c - 59.5 * S * math.cos(a)), str(i), font=f, fill=INK + (255,), anchor="mm")
        return im
    def dyn(im, n, v):
        c = n / 2; a = math.radians(-135 + 270 * v); d = ImageDraw.Draw(im)
        # classic "chicken head" knob: round base + tapered pointer lobe
        d.ellipse((c - 31 * S, c - 31 * S, c + 31 * S, c + 31 * S), fill=(18, 20, 26, 255), outline=(70, 74, 86, 255), width=int(1.4 * S))
        tip = (c + 41 * S * math.sin(a), c - 41 * S * math.cos(a)); pa = a + math.pi / 2
        w1 = 12 * S; b1 = (c + w1 * math.sin(pa), c - w1 * math.cos(pa)); b2 = (c - w1 * math.sin(pa), c + w1 * math.cos(pa))
        d.polygon([b1, tip, b2], fill=(18, 20, 26, 255)); d.line([b1, tip, b2], fill=(70, 74, 86, 255), width=int(1.4 * S))
        d.ellipse((c - 29 * S, c - 29 * S, c + 29 * S, c + 29 * S), fill=(28, 31, 40, 255))
        d.ellipse((c - 21 * S, c - 21 * S, c + 21 * S, c + 21 * S), fill=(40, 44, 56, 255), outline=(10, 12, 16, 255), width=int(1 * S))
        d.line((c, c, c + 38 * S * math.sin(a), c - 38 * S * math.cos(a)), fill=(244, 246, 250, 255), width=int(3 * S))
    return knob_frames(static, dyn)
def fader():
    w, h = FADER_W, FADER_H; out = Image.new("RGBA", (w, h * FRAMES), (0, 0, 0, 0)); top, bot = 20, h - 20
    for fr in range(FRAMES):
        v = fr / (FRAMES - 1); cy = (bot - (bot - top) * v) * S
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w * S / 2
        d.rounded_rectangle((cx - 3.5 * S, 8 * S, cx + 3.5 * S, (h - 8) * S), radius=3 * S, fill=INK + (255,))
        for i in range(11):
            y = (top + (bot - top) * i / 10) * S; long_ = i % 5 == 0
            for sg in (-1, 1): d.line((cx + sg * 10 * S, y, cx + sg * (24 if long_ else 18) * S, y), fill=INK + (255,), width=int(1.5 * S))
        f = font(EXO, 10 * S)
        for i, t in ((0, "10"), (5, "5"), (10, "0")): d.text((cx + 40 * S, (top + (bot - top) * i / 10) * S), t, font=f, fill=INK + (255,), anchor="mm")
        cw, ch = 42 * S, 26 * S; x0, y0 = cx - cw / 2, cy - ch / 2
        d.rounded_rectangle((x0 + S, y0 + 3 * S, x0 + cw + S, y0 + ch + 3 * S), radius=3 * S, fill=(0, 0, 0, 120))
        cap = Image.new("RGBA", (int(cw), int(ch)), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        for yy in range(int(ch)): cd.line((0, yy, cw, yy), fill=tuple(int(q) for q in lerp((246, 248, 252), (150, 156, 168), yy / ch)) + (255,))
        m = Image.new("L", cap.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=3 * S, fill=255); cap.putalpha(m); im.alpha_composite(cap, (int(x0), int(y0))); d = ImageDraw.Draw(im)
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=3 * S, outline=(60, 66, 80, 255), width=int(1.2 * S)); d.line((x0 + 3 * S, cy, x0 + cw - 3 * S, cy), fill=BLUE + (255,), width=int(2.4 * S))
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out
def button(state):                      # rocker switch: top half pressed = on (blue), bottom half = off
    w, h = BTN_W, BTN_H; on = state == "on"; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, bw, bh = 18, 8, 40, 42
    d.rounded_rectangle(((x0 + 1) * S, (y0 + 3) * S, (x0 + bw + 1) * S, (y0 + bh + 4) * S), radius=4 * S, fill=(0, 0, 0, 100))
    d.rounded_rectangle((x0 * S, y0 * S, (x0 + bw) * S, (y0 + bh) * S), radius=4 * S, fill=(12, 14, 18, 255))
    top = (30, 130, 240) if on else (44, 48, 60); bot = (28, 32, 42) if on else (150, 156, 168)
    y_mid = (y0 + bh / 2) * S
    d.rounded_rectangle(((x0 + 3) * S, (y0 + 3) * S, (x0 + bw - 3) * S, y_mid - 1 * S), radius=3 * S, fill=top + (255,))
    d.rounded_rectangle(((x0 + 3) * S, y_mid + 1 * S, (x0 + bw - 3) * S, (y0 + bh - 3) * S), radius=3 * S, fill=bot + (255,))
    d.line(((x0 + 8) * S, (y0 + 5) * S, (x0 + bw - 8) * S, (y0 + 5) * S), fill=(255, 255, 255, 90 if on else 30), width=int(1 * S))
    return im.resize((w, h), Image.LANCZOS)
def seg(state, label):
    on = state == "on"
    im = rrect_grad(SEG_W, SEG_H, *(((40, 130, 240), (14, 70, 170)) if on else ((236, 239, 244), (178, 184, 196))), 4, outline=(INK if not on else (6, 30, 80)), ow=1.4, hl=70 if not on else 40)
    d = ImageDraw.Draw(im); f = font(EXO, 15); d.text((SEG_W / 2, SEG_H / 2 + 0.5), label, font=f, fill=(255, 255, 255) if on else INK, anchor="mm"); return im
def bg(titles, used, kinds):
    b = brushed(W, H, (196, 200, 206), 5, 4); d = ImageDraw.Draw(b)
    for r in range(4):
        px, py, pw, ph = panel_rect(r)
        if not used[r]: continue
        d.rectangle((px, py + 10, px + pw, py + ph), outline=INK + (255,), width=2)
        d.line((px + 3, py + 13, px + pw - 3, py + 13), fill=(255, 255, 255, 120))
        t = text_img(titles[r], EXO, 12.5, INK, 0.2); tw = t.width + 30; tx = px + 22
        d.rectangle((tx, py + 2, tx + tw, py + 20), fill=(196, 200, 206, 255)); paste(b, t, tx + 15, py + 11 - t.height // 2 + 1)
        d.rectangle((px + 22, py + ph - 14, px + pw - 22, py + ph - 12), fill=NAVY + (255,))
    for xx in (0, W - 44):
        cap = vgrad(44, H, (30, 33, 40), (14, 16, 20)); b.alpha_composite(cap, (xx, 0)); d = ImageDraw.Draw(b)
        d.line((xx + (43 if xx == 0 else 0), 0, xx + (43 if xx == 0 else 0), H), fill=(210, 214, 222, 255), width=2)
        for yy in (30, H - 30): d.ellipse((xx + 15, yy - 6, xx + 27, yy + 6), fill=(120, 124, 134, 255), outline=(20, 22, 26, 255)); d.line((xx + 17, yy + 3, xx + 25, yy - 3), fill=(30, 32, 38, 255), width=2)
    side_badge(b, "DRUID", EXO, (230, 236, 246), (160, 170, 190), (14, 40, 92), BLUE, 13, 0.24)
    return b

_bg0 = bg
def bg(titles, used, kinds):
    b = _bg0(titles, used, kinds).convert('RGBA'); small_logo(b, used, (16, 20, 31), 11, (196, 200, 206)); return b
