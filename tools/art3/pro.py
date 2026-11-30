"""Hardware-panel look ("pro" skin kit) -- pilot for Overtime. Everything here is drawn at 4x and reduced."""
import sys, math, numpy as np
sys.path.insert(0, "/home/claude/work/art2")
from PIL import Image, ImageDraw, ImageFilter
from common import font, text_img, paste, vgrad, wood, logo_img, side_badge, lerp
S = 4
W, H = 1280, 628
FRAMES = 100
# ---- layout (shared by art, generator and preview) ----
PX = [56, 648]; PY = [14, 322]; PW, PH = 576, 292       # 2 x 2 panels
SLOT_W, SLOT_H = 136, 230
def panel_rect(r): return PX[r % 2], PY[r // 2], PW, PH
def slot_xy(r, c): px, py, _, _ = panel_rect(r); return px + 16 + c * SLOT_W, py + 34
KNOB = 132; FADER_W, FADER_H = 100, 156; BTN_W, BTN_H = 76, 56; SEG_W, SEG_H = 120, 34
CRM = (236, 230, 214); DIM = (150, 146, 134); OBB = (34, 92, 168); OBB2 = (84, 150, 230)
PANEL = (16, 17, 21); BG1, BG2 = (20, 21, 25), (10, 11, 14)
EXO = "exo-2-800-normal.ttf"

def _grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); return x - (n - 1) / 2, y - (n - 1) / 2

def knob_strip(frames=FRAMES, size=KNOB, bipolar=False):
    n = size * S; c = n / 2
    X, Y = _grid(n); rr = np.hypot(X, Y) / S; ang = np.arctan2(Y, X)
    img = np.zeros((n, n, 4), np.float32)
    R = 40.0
    shade = 1 - 0.34 * np.clip(rr / R, 0, 1) ** 2
    hl = np.exp(-(((X + 12 * S) ** 2 + (Y + 14 * S) ** 2) / (2 * (16 * S) ** 2))) * 0.22
    col = np.array([12, 12, 15], np.float32)[None, None, :] + np.array([46, 47, 53], np.float32)[None, None, :] * shade[:, :, None] + 255 * hl[:, :, None] * 0.5
    skirt = (rr > 31) & (rr < R); kn = 0.74 + 0.26 * (0.5 + 0.5 * np.sin(ang * 40))
    col = np.where(skirt[:, :, None], col * kn[:, :, None], col)
    capedge = (rr > 30) & (rr < 31.6); col = np.where(capedge[:, :, None], col * 0.45, col)
    img[:, :, :3] = np.clip(col, 0, 255); img[:, :, 3] = np.clip((R - rr) * S / 1.2, 0, 1) * 255
    body = Image.fromarray(img.astype("uint8"), "RGBA")
    # soft drop shadow under the knob
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - (R + 1) * S, c - (R - 3) * S, c + (R + 1) * S, c + (R + 5) * S), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * S))
    static = Image.new("RGBA", (n, n), (0, 0, 0, 0)); static.alpha_composite(sh); static.alpha_composite(body)
    d = ImageDraw.Draw(static)
    for i in range(41):                                   # minor + major ticks
        a = math.radians(-135 + 270 * i / 40); major = i % 4 == 0
        ra, rb = (46 if major else 47.5) * S, (52 if major else 50) * S
        d.line((c + ra * math.sin(a), c - ra * math.cos(a), c + rb * math.sin(a), c - rb * math.cos(a)),
               fill=(CRM if major else DIM) + (255,), width=int((1.6 if major else 1.1) * S))
    f = font(EXO, 10.5 * S)
    for i in range(11):                                   # 0..10 numerals
        a = math.radians(-135 + 270 * i / 10); tx, ty = c + 59.5 * S * math.sin(a), c - 59.5 * S * math.cos(a)
        d.text((tx, ty), str(i), font=f, fill=CRM + (255,), anchor="mm")
    out = Image.new("RGBA", (size, size * frames), (0, 0, 0, 0))
    for fr in range(frames):
        v = fr / (frames - 1); a = math.radians(-135 + 270 * v)
        im = static.copy(); dd = ImageDraw.Draw(im)
        p0, p1 = 13 * S, 37 * S
        dd.line((c + p0 * math.sin(a), c - p0 * math.cos(a), c + p1 * math.sin(a), c - p1 * math.cos(a)), fill=(246, 244, 236, 255), width=int(3.4 * S))
        for q in (p0, p1):
            qx, qy = c + q * math.sin(a), c - q * math.cos(a); rr_ = 1.7 * S
            dd.ellipse((qx - rr_, qy - rr_, qx + rr_, qy + rr_), fill=(246, 244, 236, 255))
        out.alpha_composite(im.resize((size, size), Image.LANCZOS), (0, fr * size))
    return out

def fader_strip_v(frames=FRAMES, w=FADER_W, h=FADER_H):
    out = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    top, bot = 20, h - 20                                   # cap-centre travel
    base = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(base); cx = w * S / 2
    d.rounded_rectangle((cx - 4 * S, 8 * S, cx + 4 * S, (h - 8) * S), radius=3 * S, fill=(4, 4, 6, 255), outline=(60, 62, 70, 255), width=int(1 * S))
    for i in range(11):                                     # scale ticks both sides
        y = (top + (bot - top) * i / 10) * S; long_ = i % 5 == 0
        for sgn in (-1, 1):
            x0 = cx + sgn * 10 * S; x1 = cx + sgn * (24 if long_ else 18) * S
            d.line((x0, y, x1, y), fill=(CRM if long_ else DIM) + (255,), width=int(1.4 * S))
    fnt = font(EXO, 10 * S)
    for i, t in ((0, "10"), (5, "5"), (10, "0")):
        y = (top + (bot - top) * i / 10) * S; d.text((cx + 40 * S, y), t, font=fnt, fill=CRM + (255,), anchor="mm")
    for fr in range(frames):
        v = fr / (frames - 1); cy = (bot - (bot - top) * v) * S
        im = base.copy(); dd = ImageDraw.Draw(im)
        cw, ch = 44 * S, 24 * S; x0, y0 = cx - cw / 2, cy - ch / 2
        dd.rounded_rectangle((x0 + 1 * S, y0 + 3 * S, x0 + cw + 1 * S, y0 + ch + 4 * S), radius=3 * S, fill=(0, 0, 0, 150))
        cap = Image.new("RGBA", (int(cw), int(ch)), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        for yy in range(int(ch)):
            t = yy / ch; col = lerp((104, 106, 114), (26, 27, 31), t); cd.line((0, yy, cw, yy), fill=tuple(int(q) for q in col) + (255,))
        m = Image.new("L", cap.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=3 * S, fill=255)
        cap.putalpha(m); im.alpha_composite(cap, (int(x0), int(y0)))
        dd.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=3 * S, outline=(10, 10, 12, 255), width=int(1.2 * S))
        dd.line((x0 + 3 * S, cy, x0 + cw - 3 * S, cy), fill=(246, 244, 236, 255), width=int(2 * S))
        out.alpha_composite(im.resize((w, h), Image.LANCZOS), (0, fr * h))
    return out

def led_button(state, w=BTN_W, h=BTN_H):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bw, bh = 60, 40; x0, y0 = (w - bw) / 2, 12
    d.rounded_rectangle(((x0 + 1) * S, (y0 + 3) * S, (x0 + bw + 1) * S, (y0 + bh + 4) * S), radius=4 * S, fill=(0, 0, 0, 150))
    top, bot = ((74, 76, 84), (28, 29, 33)) if state == "on" else ((56, 58, 64), (20, 21, 24))
    gr = Image.new("RGBA", im.size); gd = ImageDraw.Draw(gr)
    for yy in range(h * S): gd.line((0, yy, w * S, yy), fill=tuple(int(q) for q in lerp(top, bot, min(1, max(0, (yy / S - y0) / bh)))) + (255,))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((x0 * S, y0 * S, (x0 + bw) * S, (y0 + bh) * S), radius=4 * S, fill=255)
    im.alpha_composite(Image.composite(gr, Image.new("RGBA", im.size, (0, 0, 0, 0)), m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * S, y0 * S, (x0 + bw) * S, (y0 + bh) * S), radius=4 * S, outline=(8, 8, 10, 255), width=int(1.4 * S))
    d.line(((x0 + 6) * S, (y0 + 3) * S, (x0 + bw - 6) * S, (y0 + 3) * S), fill=(255, 255, 255, 60 if state == "on" else 26), width=int(1.2 * S))
    lx, ly = w / 2, y0 + 12
    if state == "on":
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(((lx - 9) * S, (ly - 9) * S, (lx + 9) * S, (ly + 9) * S), fill=(255, 40, 30, 150))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4 * S))); d = ImageDraw.Draw(im)
        d.ellipse(((lx - 4.5) * S, (ly - 4.5) * S, (lx + 4.5) * S, (ly + 4.5) * S), fill=(255, 84, 64, 255), outline=(40, 6, 4, 255), width=int(1 * S))
        d.ellipse(((lx - 2.2) * S, (ly - 2.8) * S, (lx + 0.6) * S, (ly - 0.4) * S), fill=(255, 200, 190, 255))
    else:
        d.ellipse(((lx - 4.5) * S, (ly - 4.5) * S, (lx + 4.5) * S, (ly + 4.5) * S), fill=(64, 20, 18, 255), outline=(10, 4, 4, 255), width=int(1 * S))
    return im.resize((w, h), Image.LANCZOS)

def seg_v(state, label, w=SEG_W, h=SEG_H):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    on = state == "on"
    if on: top, bot, edge, tc = (70, 132, 214), (30, 72, 142), (150, 198, 255), (255, 255, 255)
    else:  top, bot, edge, tc = (40, 42, 50), (22, 23, 28), (78, 80, 90), CRM
    gr = Image.new("RGBA", im.size); gd = ImageDraw.Draw(gr)
    for yy in range(h * S): gd.line((0, yy, w * S, yy), fill=tuple(int(q) for q in lerp(top, bot, yy / (h * S))) + (255,))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((S, S, w * S - S - 1, h * S - S - 1), radius=4 * S, fill=255)
    im.alpha_composite(Image.composite(gr, Image.new("RGBA", im.size, (0, 0, 0, 0)), m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S - 1, h * S - S - 1), radius=4 * S, outline=edge + (255,), width=int(1.3 * S))
    d.line((7 * S, 3 * S, (w - 7) * S, 3 * S), fill=(255, 255, 255, 60 if on else 22), width=int(1.1 * S))
    f = font(EXO, 15 * S); d.text((w * S / 2, h * S / 2 + 0.5 * S), label, font=f, fill=tc + (255,), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)

def panel_bg(titles, used, badge="OVERTIME"):
    """titles: 4 panel titles (row-groups); used: 4 bools."""
    bg = vgrad(W, H, BG1, BG2); d = ImageDraw.Draw(bg)
    F = EXO
    for r in range(4):
        if not used[r]: continue
        px, py, pw, ph = panel_rect(r)
        d.rounded_rectangle((px, py + 10, px + pw, py + ph), radius=7, fill=PANEL + (255,), outline=(120, 118, 110, 255), width=1)
        d.line((px + 8, py + 11, px + pw - 8, py + 11), fill=(255, 255, 255, 14))
        t = text_img(titles[r], F, 12, CRM, 0.18)
        tw = t.width + 28; tx = px + (pw - tw) // 2
        d.rectangle((tx, py + 4, tx + tw, py + 18), fill=(BG1[0], BG1[1], BG1[2], 255))   # break the border behind the title
        d.rectangle((tx, py + 9, tx + tw, py + 11), fill=(BG1[0], BG1[1], BG1[2], 255))
        paste(bg, t, tx + 14, py + 10 - t.height // 2 + 1)
        d.rectangle((px + 16, py + ph - 6, px + pw - 16, py + ph - 5), fill=OBB + (255,))   # blue pinstripe along the panel foot
    WW = 44
    L = wood(WW, H, 5, (48, 28, 14), (128, 82, 44), contrast=1.1); R = wood(WW, H, 13, (48, 28, 14), (128, 82, 44), flip=True, contrast=1.1)
    paste(bg, L, 0, 0); paste(bg, R, W - WW, 0); d = ImageDraw.Draw(bg)
    for xx in (WW, W - WW - 2): d.rectangle((xx, 0, xx + 1, H), fill=(8, 8, 10, 255))
    for xx in (WW + 2, W - WW - 4): d.rectangle((xx, 0, xx + 1, H), fill=OBB + (255,))
    side_badge(bg, badge, F, CRM, OBB2, (10, 11, 14), OBB, 13, 0.22)
    return bg
