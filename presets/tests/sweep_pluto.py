import subprocess,numpy as np,sys
sys.path.insert(0,"presets_pluto2")
from spec2 import BANKS
SO="/home/claude/mpc-plugin-builder-sdk/plugins/Pluto/build/native/pluto.so";SR=44100
db=lambda v:20*np.log10(max(v,1e-9))
n=sum(len(b[1]) for b in BANKS);bad=[];rms=[];pk=[]
sets=[[36],[48],[60,64,67],[72,76,79,84]]
names=[f"{b} {x}" for b,i in BANKS for x,_ in i]
for p in range(n):
    worst=-200;lo=0
    for ns in sets:
        sc=[f"0 program {p}"]+[f"200 noteon {k} 110" for k in ns]+[f"{int(2*SR)} noteoff {k} 0" for k in ns]
        open("s.txt","w").write("\n".join(sc)+"\n")
        subprocess.run(["./harness",SO,"s.txt","s.raw","3.5"],check=True)
        a=np.fromfile("s.raw",dtype=np.float32).reshape(-1,2)
        if not np.isfinite(a).all(): bad.append((names[p],"nonfinite"));continue
        worst=max(worst,db(np.abs(a).max()))
        m=a.mean(axis=1);r=max(db(np.sqrt((m[t:t+SR//2]**2).mean())) for t in range(0,len(m)-SR//2,SR//8))
        if r<-45: bad.append((names[p],"silent",ns,round(r,1)))
        if ns==[48] or ns==[60,64,67]: rms.append(r)
    pk.append(worst)
    if worst>-2: bad.append((names[p],"peak",round(worst,1)))
print("programs",n,"peak max",round(max(pk),1),"rms min/max",round(min(rms),1),round(max(rms),1))
print("issues",bad)
