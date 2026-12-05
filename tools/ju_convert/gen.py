import re,sys,json,subprocess
P='/home/claude/mpc-plugin-builder-sdk/plugins/Pluto/src/presets.inc'
vols=json.load(open('vols.json')) if len(sys.argv)>1 and sys.argv[1]=='vols' else {}
def fmt(x):
    t='%.4f'%x
    t=t.rstrip('0')
    return t+'0' if t.endswith('.') else t
rows=[l.rstrip('\n').split('|') for l in subprocess.check_output(['./conv']).decode().splitlines()]
byidx={int(r[0]):r for r in rows}
sel=[('Pad',[8,9,10,11,12,13,14],8),('Strings',[16,17,18,19,22,23],16),('Brass',[24,25,26,28,31],24),('Keys',[32,33,34,35,39],32)]
base=open('/home/claude/work/plconv/presets.inc.orig').read()
base=re.sub(r'\n\s*// ---- ju08 bank.*','',base,flags=re.S)
# volume trims for engine level differences
trim={"Bass 01 Jupiter Bass":5.5,"Bass 06 Pluck Bass":6.0,"Bass 08 Sequencer Bass":6.0,"Motion 05 Noise Wind":9.0}
for nm,d in trim.items():
    m=re.search(r'(program\("%s", \{\{kVolume, )(-?[\d.]+)(f\})'%re.escape(nm),base)
    if m and not re.search(r'trimmed',base[m.start()-20:m.start()]):
        cur=float(m.group(2)); 
        base=base[:m.start(2)]+("%.1f"%(cur+d))+base[m.end(2):]
lines=["\n        // ---- ju08 bank: converted from the Ju-08 plugin's factory sounds (MIT, Stephane Schmitz)"]
k=0
for cat,ids,_ in sel:
    n=0
    for i in ids:
        r=byidx[i]; n+=1
        nm="Ju %s %02d %s"%(cat,n,r[1].title())
        vals=dict(x.split('=') for x in r[4].split())
        items=[("Volume",vols.get(nm,-6.0)),("VelSens",40.0),("Detune",14.0),("Spread",60.0)]
        for key,val in vals.items():
            if key in('ChOn',): continue
            items.append((key,float(val)))
        if vals['ChOn']=='1':
            items+= [("ChOn",1.0),("ChSpeed",0.5),("ChDepth",50.0),("ChSpread",90.0),("ChIntensity",40.0),("ChMix",55.0)]
        body=", ".join("{k%s, %sf}"%(a,fmt(b)) for a,b in items)
        lines.append('        program("%s", {%s});'%(nm,body))
open(P,'w').write(base.rstrip('\n')+"\n"+"\n".join(lines)+"\n")
print(len(lines)-1,"presets added")
