import sys, json, re, os, random, importlib
sys.path.insert(0, "/home/claude/work/art3"); sys.path.insert(0, "/home/claude/work/art2")
from lib import *
from pages import LABELS
def load(syn):
    return importlib.import_module("themes." + syn.lower())
def get(th, name, fn):
    p = f"/home/claude/work/art3/cache/{th.NAME}_{name}.png"; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): fn().save(p)
    return Image.open(p).convert("RGBA")
def render(syn, pgname, out, seed=4):
    th = load(syn); root = f"/home/claude/mpc-plugin-builder-sdk/plugins/{syn}"
    ui = json.load(open(f"{root}/ui.json")); params = {p["name"]: p for p in json.load(open(f"{root}/build/params.json"))["params"]}
    pg = [p for p in ui["pages"] if p["name"] == pgname][0]; used = [any(c.get("param") for c in pg["controls"][r*4:r*4+4]) for r in range(4)]
    kinds = []
    for c in pg["controls"]:
        if not c.get("param"): kinds.append("empty")
        elif c["widget"] == "switch": kinds.append("choice" if params[c["param"]]["kind"] == "choice" and len(params[c["param"]]["choices"]) > 1 else "bool")
        else: kinds.append(c["widget"])
    ku = get(th, "knob", lambda: th.knob(False)); kb = get(th, "knobbi", lambda: th.knob(True)); fd = get(th, "fader", th.fader)
    bt = {s: get(th, f"btn_{s}", lambda s=s: th.button(s)) for s in ("on", "off")}
    bg = th.bg(LABELS[syn][pgname], used, kinds).convert("RGBA"); d = ImageDraw.Draw(bg); random.seed(seed); F = lambda px: font(EXO, px)
    for i, c in enumerate(pg["controls"]):
        if not c.get("param"): continue
        r, cc = divmod(i, 4); sx, sy = slot_xy(r, cc); p = params[c["param"]]; v = random.random(); w = kinds[i]; nm = p["name"]; val = p.get("display", "0.0")
        if w == "knob":
            fr = int(v * (FRAMES - 1)); strip = kb if c.get("polarity") == "bipolar" else ku; bg.alpha_composite(strip.crop((0, fr*KNOB, KNOB, fr*KNOB+KNOB)), (sx + KNOB_OFF[0], sy + KNOB_OFF[1]))
        elif w == "fader":
            fr = int(v * (FRAMES - 1)); bg.alpha_composite(fd.crop((0, fr*FADER_H, FADER_W, fr*FADER_H+FADER_H)), (sx + FADER_OFF[0], sy + FADER_OFF[1]))
        elif w == "choice":
            n = len(p["choices"]); sel = random.randrange(n)
            for j, lab in enumerate(p["choices"]):
                ox, oy = seg_off(n, j); bg.alpha_composite(th.seg("on" if j == sel else "off", lab), (sx + ox, sy + oy))
        elif w == "bool":
            bg.alpha_composite(bt["on" if random.random() < .5 else "off"], (sx + BTN_OFF[0], sy + BTN_OFF[1]))
        d.text((sx + SLOT_W//2, sy + NAME_Y + 12), nm, font=F(17), fill=th.NAME_RGB + (255,), anchor="mm")
        if w in ("knob", "fader"): d.text((sx + SLOT_W//2, sy + VALUE_Y + 12), str(val), font=F(15), fill=th.VAL_RGB + (255,), anchor="mm")
    bg.convert("RGB").save(out)
if __name__ == "__main__":
    syn, pg, out = sys.argv[1:4]; render(syn, pg, out)
