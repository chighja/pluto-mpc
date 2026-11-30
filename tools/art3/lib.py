import sys, math, numpy as np
sys.path.insert(0, "/home/claude/work/art2")
from PIL import Image, ImageDraw, ImageFilter
from common import font, text_img, paste, vgrad, wood, logo_img, side_badge, lerp
from layout import *
S = 4
EXO = "exo-2-800-normal.ttf"
def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); return x - (n - 1) / 2, y - (n - 1) / 2
def rrect_grad(w, h, top, bot, r, outline=None, ow=1.3, hl=40):
    """supersampled rounded rect with vertical gradient, optional outline and top highlight; size w x h"""
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    gr = Image.new("RGBA", im.size); gd = ImageDraw.Draw(gr)
    for yy in range(h * S): gd.line((0, yy, w * S, yy), fill=tuple(int(q) for q in lerp(top, bot, yy / (h * S))) + (255,))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((S, S, w * S - S - 1, h * S - S - 1), radius=r * S, fill=255)
    im.alpha_composite(Image.composite(gr, Image.new("RGBA", im.size, (0, 0, 0, 0)), m)); d = ImageDraw.Draw(im)
    if outline: d.rounded_rectangle((S, S, w * S - S - 1, h * S - S - 1), radius=r * S, outline=tuple(outline) + (255,), width=int(ow * S))
    if hl: d.line(((r + 3) * S, 3 * S, (w - r - 3) * S, 3 * S), fill=(255, 255, 255, hl), width=int(1.1 * S))
    return im.resize((w, h), Image.LANCZOS)
def glow_img(im, col, r=4, k=1.0):
    a = im.split()[3]; pad = r * 3
    g = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), tuple(col) + (0,))
    m = Image.new("L", g.size, 0); m.paste(a, (pad, pad)); m = m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * k * 1.6)))
    g.putalpha(m); return g, pad
def brushed(w, h, base, var=10, seed=1):
    rng = np.random.default_rng(seed)
    row = rng.normal(size=(h, 1)).astype(np.float32); row = np.convolve(row[:, 0], np.ones(3) / 3, mode="same")[:, None]
    fine = rng.normal(size=(h, w)).astype(np.float32) * 0.35
    v = (row * 1.0 + fine) * var
    img = np.clip(np.array(base, np.float32)[None, None, :] + v[:, :, None], 0, 255).astype("uint8")
    return Image.fromarray(img, "RGB").convert("RGBA")
def arc_pts(c, r, a0, a1, n=60):
    return [(c + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), c - r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def knob_frames(static_fn, dynamic_fn, frames=FRAMES, size=KNOB):
    out = Image.new("RGBA", (size, size * frames), (0, 0, 0, 0)); n = size * S
    static = static_fn(n)
    for f in range(frames):
        v = f / (frames - 1); im = static.copy(); dynamic_fn(im, n, v)
        out.alpha_composite(im.resize((size, size), Image.LANCZOS), (0, f * size))
    return out
def logo_panel(bg, rect, color, height=46, alpha=90):
    lg = logo_img(color, height); a = lg.split()[3].point(lambda v: v * alpha // 255); lg.putalpha(a)
    x, y, w, h = rect; paste(bg, lg, x + (w - lg.width) // 2, y + (h - lg.height) // 2)
def small_logo(bg, used, color, yc, back=None, height=16, pad=14):
    """Small BIG1990 wordmark at the right end of the header row of the first used panel in the top-right slot."""
    r = 1 if used[1] else (0 if used[0] else 2)
    px, py, pw, ph = panel_rect(r); lg = logo_img(color, height)
    x, y = px + pw - pad - lg.width, py + yc - lg.height // 2
    if back: ImageDraw.Draw(bg).rectangle((x - 8, y - 3, x + lg.width + 8, y + lg.height + 3), fill=tuple(back) + (255,))
    paste(bg, lg, x, y)
