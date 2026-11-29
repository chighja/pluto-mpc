import sys, json, os, re, subprocess, shutil
sys.path.insert(0,"/home/claude/work/art2")
from pages import *
from skins import *
syn=sys.argv[1]; theme=syn.lower()
root=f"/home/claude/mpc-plugin-builder-sdk/plugins/{syn}"
ui=json.load(open(f"{root}/ui.json"))
os.makedirs(f"{root}/assets",exist_ok=True)
for f in os.listdir(f"{root}/assets"): os.remove(f"{root}/assets/{f}")
for pg in ui["pages"]:
    sl=slug(pg["name"]); pg["background"]=f"bg_{sl}.png"
    im=PAGE_FN[syn](LABELS[syn][pg["name"]],rows_used(pg)); im.save(f"{root}/assets/bg_{sl}.png")
json.dump(ui,open(f"{root}/ui.json","w"),indent=2)
shutil.rmtree(f"{root}/skins",ignore_errors=True)
subprocess.run(["python3","tools/build.py",f"plugins/{syn}","--no-ui"],cwd="/home/claude/mpc-plugin-builder-sdk",check=True,capture_output=True)
shutil.rmtree(f"{root}/skins",ignore_errors=True)
subprocess.run(["python3","/home/claude/work/gen/gen_ui_sprocket.py","--params","build/params.json","--ui","ui.json","--out","skins","--assets-dir","assets","--kit-cache","build"],cwd=root,check=True,capture_output=True)
sk=f"{root}/skins"
knob_strip(KNOBS[theme],False).save(f"{sk}/knob_uni.png"); knob_strip(KNOBS[theme],True).save(f"{sk}/knob_bi.png")
fader_strip(theme).save(f"{sk}/fader_h_uni.png")
t=toggle_imgs(theme); t["on"].save(f"{sk}/toggle_on.png"); t["off"].save(f"{sk}/toggle_off.png")
params={p["name"]:p for p in json.load(open(f"{root}/build/params.json"))["params"]}
WID={2:122,3:80,4:58}; done=0
for pg in ui["pages"]:
    for c in pg["controls"]:
        if c.get("widget")=="switch":
            p=params[c["param"]]
            if p["kind"]=="choice" and len(p["choices"])>1:
                n=len(p["choices"]); sl=re.sub(r"[^A-Za-z0-9]","",p["name"])
                for i,lab in enumerate(p["choices"]):
                    for st in ("on","off"): seg_img(theme,st,WID[n],lab).save(f"{sk}/seg_{sl}_{i}_{st}.png"); done+=1
print(syn,"skins done; seg images",done)
