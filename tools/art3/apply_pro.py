import sys, json, os, re, shutil, subprocess, importlib
sys.path.insert(0, "/home/claude/work/art3"); sys.path.insert(0, "/home/claude/work/art2")
from lib import *
from pages import LABELS, slug
from preview2 import get
syn = sys.argv[1]; th = importlib.import_module("themes." + syn.lower())
root = f"/home/claude/mpc-plugin-builder-sdk/plugins/{syn}"
ui = json.load(open(f"{root}/ui.json")); ui["style"] = dict(th.STYLE)
params = {p["name"]: p for p in json.load(open(f"{root}/build/params.json"))["params"]}
os.makedirs(f"{root}/assets", exist_ok=True)
for f in os.listdir(f"{root}/assets"): os.remove(f"{root}/assets/{f}")
for pg in ui["pages"]:
    used = [any(c.get("param") for c in pg["controls"][r*4:r*4+4]) for r in range(4)]
    kinds = []
    for c in pg["controls"]:
        if not c.get("param"): kinds.append("empty")
        elif c["widget"] == "switch": kinds.append("choice" if params[c["param"]]["kind"] == "choice" and len(params[c["param"]]["choices"]) > 1 else "bool")
        else: kinds.append(c["widget"])
    sl = slug(pg["name"]); pg["background"] = f"bg_{sl}.png"
    th.bg(LABELS[syn][pg["name"]], used, kinds).convert("RGBA").save(f"{root}/assets/bg_{sl}.png")
json.dump(ui, open(f"{root}/ui.json", "w"), indent=2)
shutil.rmtree(f"{root}/skins", ignore_errors=True)
subprocess.run(["python3", "tools/build.py", f"plugins/{syn}", "--no-ui"], cwd="/home/claude/mpc-plugin-builder-sdk", check=True, capture_output=True)
shutil.rmtree(f"{root}/skins", ignore_errors=True)
r = subprocess.run(["python3", "/home/claude/work/gen/gen_ui_panels.py", "--params", "build/params.json", "--ui", "ui.json", "--out", "skins", "--assets-dir", "assets", "--kit-cache", "build"], cwd=root, capture_output=True, text=True)
print(r.stdout[-400:], r.stderr[-800:]); r.check_returncode()
sk = f"{root}/skins"
ku = get(th, "knob", lambda: th.knob(False)); kb = get(th, "knobbi", lambda: th.knob(True)); fd = get(th, "fader", th.fader)
ku.save(f"{sk}/knob_uni.png"); kb.save(f"{sk}/knob_bi.png"); fd.save(f"{sk}/fader_h_uni.png"); fd.save(f"{sk}/fader_h_bi.png")
for s in ("on", "off"): get(th, f"btn_{s}", lambda s=s: th.button(s)).save(f"{sk}/toggle_{s}.png")
done = 0
for pg in ui["pages"]:
    for c in pg["controls"]:
        if c.get("widget") == "switch":
            p = params[c["param"]]
            if p["kind"] == "choice" and len(p["choices"]) > 1:
                sl2 = re.sub(r"[^A-Za-z0-9]", "", p["name"])
                for i, lab in enumerate(p["choices"]):
                    for st in ("on", "off"): th.seg(st, lab).save(f"{sk}/seg_{sl2}_{i}_{st}.png"); done += 1
print(syn, "pro skin applied; seg images", done)
