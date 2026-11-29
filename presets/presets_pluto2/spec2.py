from base import *
CH=(0.4,45,70,35,50); CH2=(0.7,35,80,40,45); CHJ=(0.5,50,90,40,55)   # lush ensemble chorus (Jupiter style)
def D(base,**k0):
    def f(**k): return mk(**{**base,**k0,**k})
    return f
LS=D(dict(mode='solo',o1=(8,'saw',50),o2=(8,'saw',50,6),cut=2200,res=18,ea=30,fe=(5,400,50,250),ae=(3,300,85,200),porta=1.5,lfo=('tri',5.5,400),lm=(0.12,0,0,0),vel=45,ch=CHJ))
LB=D(dict(mode='solo',o1=(8,'saw',50),o2=(8,'saw',50,7),cut=4500,res=22,ea=35,fe=(3,450,55,250),ae=(2,300,88,180),porta=1,lfo=('tri',5.5,300),lm=(0.1,0,0,0),vel=50,ch=CHJ,dl=dict(t=360,fb=25,mix=16)))
BS=D(dict(mode='solo',o1=(16,'saw',50),o2=(16,'pls',40,0),lv=(100,70),cut=500,res=20,ea=55,kf=40,vel=50,fe=(2,300,15,150),ae=(2,250,85,100),porta=0,legato=0,hpf=20))
PD=D(dict(o1=(8,'saw',50),o2=(8,'saw',50,8),lv=(100,85),cut=1800,res=15,ea=25,kf=70,fe=(700,900,60,900),ae=(600,500,85,1200),det=18,spr=95,ch=CHJ))
SY=D(dict(o1=(8,'saw',50),o2=(8,'saw',50,8),lv=(100,85),cut=2800,res=22,ea=40,fe=(5,500,40,300),ae=(4,400,80,300),ch=CH))
KY=D(dict(o1=(8,'pls',40),o2=(8,'tri',50,4),lv=(100,40),cut=2200,res=8,ea=45,kf=90,fe=(1,400,10,250),ae=(1,900,0,250),vel=65,ch=CH))
MT=D(dict(o1=(8,'saw',50),o2=(8,'saw',50,8),cut=1400,res=35,ea=20,fe=(10,500,60,300),ae=(8,400,85,400),ch=CH))
BR=D(dict(o1=(8,'saw',50),o2=(8,'saw',50,7),cut=1400,res=12,ea=50,fe=(45,500,55,200),ae=(30,300,90,180),vel=55,ch=CHJ))
PK=D(dict(o1=(8,'pls',35),o2=(8,'saw',50,6),cut=1000,res=22,ea=65,kf=90,fe=(1,220,5,140),ae=(1,350,10,150),vel=60,ch=CH))
B=[]
B.append(("Lead Soft",[
 ("Soft Sync Lead",LS(o2=(8,'saw',50,0),sync=1,ep=3,ed='osc2',lv=(40,100),cut=1800,res=12,fe=(30,600,50,250),dl=dict(t=380,fb=25,mix=16))),
 ("Flute Lead",LS(o1=(8,'tri',50),o2=(4,'tri',50,0),lv=(100,35),noise=4,cut=2400,res=5,ea=20,ae=(40,300,90,150),lfo=('tri',5,700),lm=(0.15,0,0,0),dl=dict(t=330,fb=20,mix=14))),
 ("Mellow Lead",LS(o1=(8,'tri',50),o2=(8,'saw',50,5),lv=(100,50),cut=1400,res=8,ea=25,dl=dict(t=360,fb=25,mix=18))),
 ("Vox Humana",LS(o1=(8,'pls',25),o2=(8,'saw',50,4),lv=(100,50),cut=1500,res=40,ea=30,porta=2,lfo=('tri',5.2,500),lm=(0.1,0,0,0))),
 ("Warm Solo",LS(o2=(8,'saw',50,9),cut=1600,res=10,porta=2.5)),
 ("Pulse Solo",LS(o1=(8,'pls',30),o2=(8,'pls',45,6),cut=2200,res=15,lfo=('tri',1,0),lm=(0,35,0,0))),
 ("Cello Lead",LS(o1=(16,'saw',50),o2=(8,'saw',50,6),cut=1200,res=10,fe=(110,500,70,300),ae=(90,300,90,350))),
 ("Violin Solo",LS(o2=(8,'saw',50,5),cut=2600,res=8,fe=(60,500,70,250),ae=(50,300,90,250),lfo=('tri',5.6,600),lm=(0.25,0,0,0),porta=1)),
 ("Oboe Lead",LS(o1=(8,'pls',20),o2=(8,'saw',50,3),lv=(100,50),cut=1500,res=38,ae=(25,300,90,150))),
 ("Whistle",LS(o1=(4,'tri',50),o2=(4,'tri',50,0),lv=(100,35),cut=5000,res=0,ea=0,ae=(30,300,90,200),lfo=('tri',5,700),lm=(0.25,0,0,0),porta=3)),
 ("Breath Lead",LS(o1=(8,'tri',50),o2=(8,'pls',30,0),lv=(100,40),noise=8,cut=1800,res=15,ea=25,fe=(40,400,60,200),ae=(35,300,90,200))),
]))
B.append(("Lead Bright",[
 ("Sync Sweep Lead",LB(o2=(4,'saw',50,0),sync=1,lv=(30,100),ep=7,ed='osc2',cut=5000,res=25,fe=(3,700,35,300))),
 ("Jupiter Lead",LB(cut=4500,res=22)),
 ("Screaming Sync",LB(o2=(4,'saw',50,0),sync=1,lv=(0,100),ep=9,ed='osc2',cut=7000,res=35,fe=(2,600,60,250))),
 ("Cross Mod Lead",LB(o1=(8,'tri',50),o2=(4,'saw',50,2),xmod=35,cut=4000,res=15)),
 ("Pop Lead",LB(o1=(8,'pls',30),o2=(8,'saw',50,6),cut=3200,res=25,ea=50,fe=(2,300,35,200),porta=1,dl=dict(div='1/8',fb=30,mix=18))),
 ("Fat Unison",mk(mode='uni',o1=(8,'saw',50),o2=(8,'saw',50,5),det=28,spr=90,cut=4200,res=18,ea=35,fe=(4,450,50,250),ae=(3,300,85,200),lfo=('tri',5.5,500),lm=(0.12,0,0,0),ch=CHJ,dl=dict(t=380,fb=28,mix=18))),
 ("Octave Lead",LB(o2=(4,'saw',50,4),cut=5500,res=18)),
 ("Hard Pulse",LB(o1=(8,'pls',20),o2=(8,'pls',30,8),cut=5000,res=25,lfo=('tri',0.8,0),lm=(0.1,30,0,0))),
 ("Zap Lead",LB(sync=1,o2=(8,'saw',50,0),lv=(0,100),ep=12,ed='osc2',cut=5000,res=25,fe=(1,250,30,200),ae=(1,300,85,200))),
 ("Square Lead",LB(o1=(8,'sqr',50),o2=(8,'sqr',50,6),cut=3500,res=18)),
 ("Sci-Fi Lead",LB(sync=1,o2=(4,'sqr',50,0),lv=(30,100),ep=7,ed='osc2',cut=3500,res=30,fe=(3,700,35,300),ph=(0.4,60,1000,55,6,40),dl=dict(t=400,fb=40,mix=25))),
 ("Unison Stack",mk(mode='uni',o1=(8,'saw',50),o2=(8,'saw',50,7),det=40,spr=100,cut=5500,res=15,ea=30,fe=(3,400,60,250),ae=(3,300,85,200),ch=CHJ,dl=dict(t=380,fb=28,mix=18))),
]))
B.append(("Bass",[
 ("Jupiter Bass",BS()),("Sync Bass",BS(o2=(16,'saw',50,0),sync=1,lv=(30,100),ep=5,ed='osc2',cut=600,res=30,fe=(1,260,10,140))),
 ("Fat Bass",BS(o1=(16,'saw',50),o2=(16,'saw',50,7),lv=(100,100),cut=650)),
 ("Pulse Bass",BS(o1=(16,'pls',35),o2=(16,'pls',45,6),cut=900,res=15)),
 ("Sub Bass",BS(o1=(32,'sqr',50),o2=(32,'tri',50,0),lv=(100,70),cut=350,res=5,ea=25,fe=(2,300,30,150),ae=(4,300,90,150))),
 ("Pluck Bass",BS(cut=450,res=25,ea=65,fe=(1,180,0,100),ae=(1,300,40,120))),
 ("Funk Bass",BS(o1=(16,'pls',40),o2=(16,'saw',50,0),cut=420,res=35,ea=80,fe=(1,140,5,90),ae=(1,200,55,100),eq=dict(mf=(900,1.2,3)))),
 ("Sequencer Bass",BS(o1=(16,'saw',50),o2=(16,'saw',50,12),cut=550,res=40,ea=70,fe=(1,200,5,110),ae=(1,220,60,90),slope=12)),
 ("Acid-ish Bass",BS(o2=(16,'saw',50,0),lv=(100,0),cut=350,res=70,ea=75,fe=(1,200,10,120),porta=3)),
 ("Rubber Bass",BS(o1=(16,'tri',50),o2=(16,'saw',50,3),cut=400,res=45,ea=70,fe=(2,260,15,120),ep=3,ed='osc2')),
 ("Dual Bass",BS(mode='dual',o1=(16,'saw',50),o2=(16,'saw',50,10),det=18,spr=40,cut=650,res=25,ea=60,ch=CH)),
 ("Poly Bass",mk(o1=(16,'saw',50),o2=(16,'saw',50,8),cut=650,res=25,ea=60,fe=(2,300,15,150),ae=(2,250,85,100),ch=CH)),
]))
B.append(("Pad",[
 ("Warm Pad",PD()),("Sweep Pad",PD(lfo=('tri',0.12,0),lm=(0,0,45,0),res=35,ph=(0.15,60,800,50,6,40))),
 ("Jupiter Strings",PD(cut=3500,res=5,ea=10,fe=(300,600,70,400),ae=(280,400,90,500))),
 ("Slow Strings",PD(cut=3500,res=5,ea=10,ae=(900,400,90,900),fe=(800,600,70,800))),
 ("Choir Pad",PD(o1=(8,'pls',30),o2=(8,'tri',50,6),lv=(100,70),cut=1100,res=30,ea=10,ph=(0.2,40,900,30,4,25))),
 ("Glass Pad",PD(o2=(2,'tri',50,5),lv=(100,30),cut=6000,res=12,ea=10,kf=100,dl=dict(div='1/8D',fb=40,mix=25))),
 ("Space Pad",PD(o1=(16,'saw',50),o2=(8,'saw',50,12),cut=1300,res=18,fe=(1200,1500,60,1500),ae=(1100,600,85,2500),ph=(0.08,70,600,60,8,50),dl=dict(t=700,fb=55,mix=35,damp=4500))),
 ("Dark Pad",PD(o1=(16,'saw',50),o2=(8,'tri',50,6),cut=700,res=10,ea=15,kf=40,ae=(800,500,85,1500))),
 ("Evolving Pad",PD(o1=(8,'pls',40),lfo=('tri',0.18,0),lm=(0,70,25,0),cut=1600,res=25,fe=(900,1200,60,1000),ae=(800,600,85,1500),dl=dict(t=500,fb=40,mix=25))),
 ("Air Pad",PD(o2=(8,'tri',50,9),noise=6,cut=4500,res=8,ea=10,kf=90,ae=(700,500,85,1600),dl=dict(t=540,fb=40,mix=25))),
 ("Sync Pad",PD(o2=(4,'saw',50,0),sync=1,lv=(30,100),cut=2500,res=15,lfo=('tri',0.25,0),lm=(0,0,20,0))),
 ("Dual Pad",PD(mode='dual',det=22,cut=2000)),
]))
B.append(("Synth",[
 ("Poly Synth",SY()),("Saw Stack",SY(mode='dual',o2=(8,'saw',50,14),det=22,spr=100,cut=3500,res=15,ch=CH2)),
 ("Sync Poly",SY(o2=(4,'saw',50,0),sync=1,lv=(30,100),ep=4,ed='osc2',cut=3000,res=20,ea=30,fe=(4,700,40,300))),
 ("Pulse Poly",SY(o1=(8,'pls',35),o2=(8,'pls',55,7),cut=2400,lfo=('tri',0.7,0),lm=(0,40,0,0))),
 ("Square Poly",SY(o1=(8,'sqr',50),o2=(8,'sqr',50,7),cut=2000)),
 ("Hollow Synth",SY(o1=(8,'pls',15),o2=(8,'tri',50,5),lv=(100,70),cut=1800,res=30,ph=(0.3,50,900,40,4,30))),
 ("Cross Mod Poly",SY(o1=(8,'tri',50),o2=(8,'saw',50,0),xmod=30,cut=3000,res=15)),
 ("Space Whistle",SY(o1=(4,'tri',50),o2=(2,'tri',50,5),lv=(100,40),cut=6000,res=5,ea=10,kf=100,ae=(80,400,80,500),lfo=('tri',5,900),lm=(0.2,0,0,0),dl=dict(t=420,fb=35,mix=24))),
 ("Ensemble",SY(o2=(8,'saw',50,10),cut=3200,res=8,ea=15,fe=(200,600,70,400),ae=(180,400,90,500),spr=100,ch=CHJ)),
 ("Unison Synth",mk(mode='uni',o1=(8,'saw',50),o2=(8,'saw',50,7),det=30,spr=100,cut=3000,res=20,ea=35,fe=(5,500,40,300),ae=(4,400,80,300),ch=CH)),
 ("Soft Poly",SY(o1=(8,'tri',50),o2=(8,'saw',50,6),lv=(100,60),cut=1500,res=10,ea=30)),
 ("80s Stab",SY(o1=(8,'saw',50),o2=(8,'saw',50,8),cut=1200,res=18,ea=70,fe=(2,250,10,140),ae=(2,300,35,160),vel=60,ch=CHJ)),
]))
B.append(("Keys",[
 ("Tremolo Keys",KY(lfo=('tri',5.5,0),lm=(0,0,0,40),cut=2200,fe=(2,500,30,300),ae=(2,700,60,400))),
 ("Pluck Keys",KY(o2=(8,'saw',50,5),lv=(100,60),cut=1000,res=15,ea=60,fe=(1,260,15,160),ae=(1,500,30,220))),
 ("Clav",KY(o1=(8,'pls',18),o2=(8,'pls',25,3),lv=(100,70),cut=1400,res=20,ea=60,fe=(1,150,10,90),ae=(1,300,45,100),vel=70,eq=dict(hf=(4500,2)),ch=None)),
 ("Organ",KY(o1=(8,'sqr',50),o2=(4,'sqr',50,0),lv=(100,70),cut=5000,res=0,ea=0,fe=(2,200,100,100),ae=(2,100,100,90),vel=10,ph=(0.8,40,1200,20,4,30))),
 ("Marimba",KY(o1=(8,'tri',50),o2=(4,'sqr',50,0),lv=(100,30),cut=1600,res=5,ea=40,fe=(1,250,5,120),ae=(1,700,0,200),vel=70,ch=None)),
 ("Vibraphone",KY(o1=(8,'tri',50),o2=(2,'tri',50,0),lv=(100,35),cut=3500,res=5,ea=20,fe=(1,500,20,300),ae=(1,2000,0,900),lfo=('tri',5.5,0),lm=(0,0,0,30))),
 ("E-Piano",KY(o1=(8,'tri',50),o2=(2,'tri',50,1),xmod=8,lv=(100,25),cut=3000,res=5,ea=25,fe=(1,500,15,300),ae=(1,1800,0,300),vel=70,lfo=('tri',4.5,0),lm=(0,0,0,12))),
 ("Harpsichord",KY(o1=(8,'pls',15),o2=(4,'pls',20,2),lv=(100,60),cut=2800,res=10,ea=55,fe=(1,150,10,80),ae=(1,600,0,120),eq=dict(hf=(5000,2)),vol=-9,ch=None)),
 ("Glass Keys",KY(o1=(8,'tri',50),o2=(2,'tri',50,0),lv=(100,50),cut=6500,res=8,ea=10,kf=100,fe=(1,500,20,300),ae=(1,1400,0,500),dl=dict(div='1/8D',fb=30,mix=20))),
 ("Bell Keys",KY(o1=(8,'tri',50),o2=(2,'tri',50,7),xmod=22,lv=(100,55),cut=7000,res=6,ea=5,kf=100,fe=(1,500,20,400),ae=(1,2200,0,1500),dl=dict(div='1/4D',fb=35,mix=22))),
 ("Soft Keys",KY(o1=(8,'tri',50),o2=(8,'saw',50,4),lv=(100,35),cut=1400,res=5,ea=30,fe=(2,600,20,300),ae=(2,1600,0,350),vel=60,dl=dict(t=300,fb=18,mix=12))),
 ("Mallet Keys",KY(o1=(8,'tri',50),o2=(4,'tri',50,0),lv=(100,45),cut=2200,res=5,ea=40,fe=(1,250,5,150),ae=(1,700,0,200),vel=70)),
]))
B.append(("Motion",[
 ("Sample & Hold",MT(cut=1200,res=45,ea=20,lfo=('rnd',7,0),lm=(0,0,55,0),dl=dict(div='1/8',fb=40,mix=25))),
 ("Auto Sweeper",MT(cut=1500,res=40,ea=10,fe=(10,500,70,300),lfo=('tri',0.4,0),lm=(0,0,70,0),ph=(0.3,70,900,55,6,50))),
 ("Pulse Motion",MT(o1=(8,'pls',50),o2=(8,'pls',50,5),cut=2500,res=20,lfo=('tri',2.5,0),lm=(0,60,0,0),ch=CH2)),
 ("Rise FX",MT(o2=(8,'saw',50,30),noise=15,cut=300,res=45,ea=90,fe=(2500,500,100,800),ae=(1800,300,90,900),ep=2,ed='osc2',spr=100,dl=dict(t=600,fb=45,mix=30))),
 ("Noise Wind",MT(lv=(0,0),noise=70,cut=1600,res=50,ea=20,fe=(900,900,60,900),ae=(800,600,90,1400),lfo=('rnd',0.5,0),lm=(0,0,40,0),spr=100,dl=dict(t=700,fb=45,mix=30))),
 ("Sync Sweep",MT(o2=(4,'saw',50,0),sync=1,lv=(0,100),ep=9,ed='osc2',cut=3500,res=15,ea=25,fe=(5,1200,30,500),dl=dict(div='1/8D',fb=35,mix=22))),
 ("Phase Motion",MT(cut=2200,res=15,fe=(30,500,60,300),ae=(20,400,90,500),ph=(0.25,80,700,65,8,60))),
 ("Trem Pad",MT(cut=1800,res=10,ea=15,fe=(200,600,70,400),ae=(150,400,90,600),lfo=('tri',5,0),lm=(0,0,0,40),ch=CH2,spr=100)),
 ("Random Arp Pad",MT(o1=(8,'pls',40),o2=(8,'saw',50,6),cut=1400,res=40,ea=15,lfo=('rnd',4,0),lm=(0,40,40,0),dl=dict(div='1/8D',fb=45,mix=28))),
 ("Slow Wash",MT(o2=(8,'saw',50,11),cut=1000,res=30,ea=30,fe=(1500,1500,60,1500),ae=(1200,500,85,2200),lfo=('tri',0.1,0),lm=(0,0,40,0),spr=100,ph=(0.1,70,600,60,8,45),dl=dict(t=650,fb=50,mix=32))),
 ("Arp Pluck",MT(o1=(8,'pls',30),cut=900,res=25,ea=65,fe=(1,220,10,150),ae=(1,300,20,150),vel=60,dl=dict(div='1/8D',fb=45,mix=30))),
]))
B.append(("Brass",[
 ("Jupiter Brass",BR()),("Bright Brass",BR(cut=2400,ea=55,fe=(30,450,60,180))),
 ("Soft Brass",BR(o2=(8,'tri',50,5),cut=1000,res=8,ea=35,fe=(120,600,60,250),ae=(90,300,90,260))),
 ("Brass Section",BR(mode='dual',o2=(8,'saw',50,9),det=14,cut=1500,res=10,fe=(50,500,55,200),ae=(35,300,90,200),spr=85,ch=CH2)),
 ("Brass Stab",BR(cut=1000,res=15,ea=70,fe=(2,220,10,120),ae=(2,260,35,140),vel=60,eq=dict(mf=(2200,1.0,3)))),
 ("Fanfare",BR(o2=(4,'saw',50,4),lv=(100,50),cut=2600,res=10,fe=(10,500,70,250),ae=(6,350,90,300),dl=dict(t=380,fb=30,mix=20))),
 ("Mellow Horn",BR(o1=(8,'saw',50),o2=(8,'tri',50,5),lv=(100,50),cut=900,res=6,ea=30,fe=(110,500,60,250),ae=(80,300,90,300))),
 ("Slow Swell Brass",BR(cut=900,res=12,ea=60,fe=(700,900,60,500),ae=(500,300,90,600),dl=dict(t=450,fb=35,mix=18))),
 ("Synth Brass 2",BR(o1=(8,'pls',35),cut=1800,res=18,ea=55,fe=(25,600,45,220),ae=(15,350,85,200),lfo=('tri',5.5,500),lm=(0.15,0,0,0),dl=dict(t=320,fb=25,mix=15))),
 ("Dark Brass",BR(o1=(16,'saw',50),lv=(80,100),cut=800,res=10,ea=40,fe=(80,600,55,250),ae=(60,300,90,250),eq=dict(hf=(5000,-4)))),
 ("Unison Brass",mk(mode='uni',o1=(8,'saw',50),o2=(8,'saw',50,6),det=20,spr=80,cut=1600,res=12,ea=50,fe=(40,500,55,200),ae=(25,300,90,200),ch=CHJ)),
 ("Pulse Brass",BR(o1=(8,'pls',30),o2=(8,'pls',45,6),cut=1500,res=14,fe=(35,500,55,200),ae=(25,300,85,200),lfo=('tri',0.6,0),lm=(0,30,0,0))),
]))
B.append(("Pluck",[
 ("Arp Pluck 2",PK(dl=dict(div='1/8D',fb=45,mix=30))),("Synth Pluck",PK(o1=(8,'saw',50),o2=(8,'saw',50,8),lv=(100,80),fe=(1,260,10,150),ae=(1,450,20,200))),
 ("Pizzicato",PK(o1=(8,'saw',50),o2=(8,'saw',50,7),cut=700,res=12,ea=60,fe=(1,160,0,100),ae=(1,300,0,120),spr=90)),
 ("Harp",PK(o1=(8,'tri',50),o2=(4,'tri',50,0),lv=(100,45),cut=3500,res=5,ea=20,fe=(1,400,10,200),ae=(1,1200,0,500),dl=dict(div='1/8D',fb=30,mix=18))),
 ("Kalimba",PK(o1=(8,'tri',50),o2=(2,'tri',50,0),lv=(100,40),cut=3500,res=5,ea=10,fe=(1,250,0,150),ae=(1,700,0,250),dl=dict(div='1/8',fb=30,mix=18))),
 ("Muted Pluck",PK(o1=(8,'pls',25),o2=(8,'pls',35,4),cut=600,res=15,ea=55,fe=(1,130,0,80),ae=(1,180,0,80))),
 ("Stab Pluck",PK(o1=(8,'saw',50),o2=(8,'saw',50,10),cut=1100,res=18,ea=70,fe=(1,200,5,120),ae=(1,260,10,120),eq=dict(mf=(2500,1.0,3)))),
 ("Pulse Pluck",PK(o1=(8,'pls',20),o2=(8,'pls',40,6),cut=1000,fe=(1,220,5,120),ae=(1,350,10,150),lfo=('tri',1,0),lm=(0,30,0,0))),
 ("Wood Pluck",PK(o1=(8,'sqr',50),o2=(8,'tri',50,0),lv=(100,60),cut=700,res=18,ea=50,fe=(1,140,0,80),ae=(1,250,0,100))),
 ("Delay Pluck",PK(cut=1000,fe=(1,220,10,140),ae=(1,300,15,150),dl=dict(div='1/8D',fb=50,mix=32))),
 ("Sync Pluck",PK(o2=(8,'saw',50,0),sync=1,lv=(30,100),ep=6,ed='osc2',cut=1500,fe=(1,260,5,150),ae=(1,380,10,150))),
]))
BANKS=B
names=[n for _,i in B for n,_ in i]; assert len(set(names))==len(names),[n for n in names if names.count(n)>1]
print(sum(len(i) for _,i in B),[len(i) for _,i in B])
