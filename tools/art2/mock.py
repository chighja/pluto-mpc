import sys,json,re
sys.path.insert(0,"/home/claude/work/art2")
from common import *
from skins import *
syn,pgname,out=sys.argv[1:4]
root=f"/home/claude/mpc-plugin-builder-sdk/plugins/{syn}"
ui=json.load(open(f"{root}/ui.json")); st=ui["style"]
col=lambda h:tuple(int(h[i:i+2],16) for i in (2,4,6))
params={p["name"]:p for p in json.load(open(f"{root}/build/params.json"))["params"]}
pg=[p for p in ui["pages"] if p["name"]==pgname][0]
bg=Image.open(f"{root}/assets/{pg['background']}").convert("RGBA")
bgc=Image.new("RGBA",bg.size,col(st["background"])+(255,)); bgc.alpha_composite(bg); bg=bgc
sk=f"{root}/skins"; ku=Image.open(f"{sk}/knob_uni.png"); kb=Image.open(f"{sk}/knob_bi.png"); fd=Image.open(f"{sk}/fader_h_uni.png")
d=ImageDraw.Draw(bg); F=lambda px:font("exo-2-800-normal.ttf",px)
import random; random.seed(3)
for i,c in enumerate(pg["controls"]):
    if not c.get("param"): continue
    r,cc=divmod(i,4); x,y=SLOT_X[cc],SLOT_Y[r]; p=params[c["param"]]; v=random.random()
    nm=p["name"]; w=c["widget"]
    if w=="knob":
        fr=int(v*126); k=(kb if c.get("polarity")=="bipolar" else ku).crop((0,fr*90,90,fr*90+90)).resize((77,77),Image.LANCZOS)
        bg.alpha_composite(k,(x+15,y+15)); d.text((x+104,y+14),nm,font=F(20),fill=col(st["muted"])+(255,)); d.text((x+104,y+54),p.get("display","0.0"),font=F(24),fill=col(st["text"])+(255,))
    elif w=="fader":
        fr=int(v*126); bg.alpha_composite(fd.crop((0,fr*36,248,fr*36+36)),(x+15,y+54)); d.text((x+15,y+10),nm,font=F(20),fill=col(st["muted"])+(255,)); d.text((x+263,y+10),p.get("display","0.0"),font=F(22),fill=col(st["text"])+(255,),anchor="ra")
    elif w=="switch":
        if p["kind"]=="choice" and len(p["choices"])>1:
            n=len(p["choices"]); sl=re.sub(r"[^A-Za-z0-9]","",nm); xs={2:[15,141],3:[15,99,183],4:[15,77,139,201]}[n]; sel=random.randrange(n)
            d.text((x+15,y+10),nm,font=F(20),fill=col(st["muted"])+(255,))
            for j,xx in enumerate(xs): bg.alpha_composite(Image.open(f"{sk}/seg_{sl}_{j}_{'on' if j==sel else 'off'}.png"),(x+xx,y+54))
        else:
            on=random.random()<0.5; t=Image.open(f"{sk}/toggle_{'on' if on else 'off'}.png")
            d.text((x+15,y+14),nm,font=F(20),fill=col(st["muted"])+(255,)); d.text((x+15,y+54),"On" if on else "Off",font=F(24),fill=col(st["text"])+(255,)); bg.alpha_composite(t,(x+196,y+38))
bg.convert("RGB").save(out)
