import sys, json, re, os, random
sys.path.insert(0, "/home/claude/work/art3"); sys.path.insert(0, "/home/claude/work/art2")
from pro import *
from pages import LABELS
root = "/home/claude/mpc-plugin-builder-sdk/plugins/Overtime"
cache = "/home/claude/work/art3/cache"; os.makedirs(cache, exist_ok=True)
def get(name, fn):
    p = f"{cache}/{name}.png"
    if not os.path.exists(p): fn().save(p)
    return Image.open(p).convert("RGBA")
ku = get("knob", lambda: knob_strip()); fd = get("fader", lambda: fader_strip_v())
bt = {s: get(f"btn_{s}", lambda s=s: led_button(s)) for s in ("on", "off")}
ui = json.load(open(f"{root}/ui.json")); params = {p["name"]: p for p in json.load(open(f"{root}/build/params.json"))["params"]}
col = lambda h: tuple(int(h[i:i+2], 16) for i in (2, 4, 6))
def render(pgname, out):
    pg = [p for p in ui["pages"] if p["name"] == pgname][0]
    used = [any(c.get("param") for c in pg["controls"][r*4:r*4+4]) for r in range(4)]
    bg = panel_bg(LABELS["Overtime"][pgname], used); d = ImageDraw.Draw(bg)
    random.seed(4); F = lambda px: font(EXO, px)
    for i, c in enumerate(pg["controls"]):
        if not c.get("param"): continue
        r, cc = divmod(i, 4); sx, sy = slot_xy(r, cc); p = params[c["param"]]; v = random.random(); w = c["widget"]; nm = p["name"]
        val = p.get("display", "0.0")
        if w == "knob":
            fr = int(v * 126); bg.alpha_composite(ku.crop((0, fr*KNOB, KNOB, fr*KNOB+KNOB)), (sx + (SLOT_W-KNOB)//2, sy + 12))
        elif w == "fader":
            fr = int(v * 126); bg.alpha_composite(fd.crop((0, fr*FADER_H, FADER_W, fr*FADER_H+FADER_H)), (sx + (SLOT_W-FADER_W)//2 - 10, sy + 6))
        elif w == "switch":
            if p["kind"] == "choice" and len(p["choices"]) > 1:
                n = len(p["choices"]); sel = random.randrange(n); tot = n*SEG_H + (n-1)*4; y0 = sy + 6 + (156 - tot)//2
                for j, lab in enumerate(p["choices"]):
                    bg.alpha_composite(seg_v("on" if j == sel else "off", lab), (sx + (SLOT_W-SEG_W)//2, y0 + j*(SEG_H+4)))
                val = p["choices"][sel]
            else:
                on = random.random() < 0.5; bg.alpha_composite(bt["on" if on else "off"], (sx + (SLOT_W-BTN_W)//2, sy + 54)); val = "On" if on else "Off"
        d.text((sx + SLOT_W//2, sy + 176), nm, font=F(17), fill=CRM + (255,), anchor="mm")
        if w in ("knob", "fader"): d.text((sx + SLOT_W//2, sy + 201), str(val), font=F(15), fill=(150, 160, 178, 255), anchor="mm")
    bg.convert("RGB").save(out)
for pgn in sys.argv[1:]: render(pgn, f"/home/claude/work/art3/pro_{re.sub('[^a-z]','',pgn.lower())}.png")
