import subprocess, numpy as np, json, sys, os
sys.path.insert(0,"presets_pluto2")
from spec2 import BANKS
SO="/home/claude/mpc-plugin-builder-sdk/plugins/Pluto/build/native/pluto.so"; SR=44100
VOLF="presets_pluto2/volumes.json"
vols=json.load(open(VOLF)) if os.path.exists(VOLF) else {}
db=lambda v:20*np.log10(max(v,1e-9))
res={}
for bi,(bank,items) in enumerate(BANKS):
    for si,(name,d) in enumerate(items):
        i=sum(len(b[1]) for b in BANKS[:bi])+si; poly=d['kMode'] in (0,1)
        notes=[48,52,55] if poly else [48]
        sc=[f"0 program {i}"]+[f"200 noteon {n} 100" for n in notes]+[f"{int(2.5*SR)} noteoff {n} 0" for n in notes]
        open("m.txt","w").write("\n".join(sc)+"\n")
        subprocess.run(["./harness",SO,"m.txt","m.raw","4.5"],check=True)
        a=np.fromfile("m.raw",dtype=np.float32).reshape(-1,2); assert np.isfinite(a).all()
        m=a.mean(axis=1)
        w=SR//2; best=-200
        for t in range(0,len(m)-w,w//4): best=max(best,db(np.sqrt((m[t:t+w]**2).mean())))
        pk=db(np.abs(a).max())
        res[i]=(best,pk,d['kVolume'] if str(i) not in vols else vols[str(i)])
target=float(sys.argv[1]) if len(sys.argv)>1 else -19
new={}
for i,(rms,pk,v) in res.items():
    adj=min(target-rms, -3.0-pk)       # keep peak <= -3 dBFS
    nv=max(-40.0,min(6.0,v+adj)); new[str(i)]=round(float(nv),1)
json.dump(new,open(VOLF,"w"))
print("rms range",round(min(r[0] for r in res.values()),1),round(max(r[0] for r in res.values()),1),"peak max",round(max(r[1] for r in res.values()),1))
print("vol range",min(new.values()),max(new.values()))
