# Pluto factory presets: 6 banks x 12. program number = bank*12 + slot.
FEET={32:0,16:1,8:2,4:3,2:4}
WAVE={'tri':0,'saw':1,'pls':2,'sqr':3}
MODE={'poly':0,'dual':1,'uni':2,'solo':3}
LFO={'tri':0,'saw':1,'sqr':2,'rnd':3}
DIV=['1/64','1/32T','1/32','1/16T','1/16','1/8T','1/16D','1/8','1/4T','1/8D','1/4','1/2T','1/4D','1/2','1/2D','1/1','2/1']
STG={2:0,4:1,6:2,8:3,12:4}

def mk(mode='poly',o1=(8,'saw',50),o2=(8,'saw',50,7),sync=0,xmod=0,lv=(100,80),noise=0,
       ep=0,ed='both',hpf=20,cut=3000,res=20,slope=24,ea=40,kf=50,vel=40,
       fe=(5,400,30,300),ae=(3,300,80,250),lfo=('tri',5,0),lm=(0,0,0,0),wheel=(0.5,0),
       porta=0,legato=1,det=12,spr=60,bend=2,eq=None,ph=None,ch=None,dl=None,vol=-6):
    d={}
    assert porta<=4,porta
    d['kVolume']=vol; d['kMode']=MODE[mode]; d['kPorta']=porta; d['kLegato']=legato
    d['kDetune']=det; d['kSpread']=spr; d['kBendRange']=bend
    d['kO1Range']=FEET[o1[0]]; d['kO1Wave']=WAVE[o1[1]]; d['kO1PW']=o1[2]
    d['kO2Range']=FEET[o2[0]]; d['kO2Wave']=WAVE[o2[1]]; d['kO2PW']=o2[2]; d['kO2Tune']=o2[3]
    d['kSync']=sync; d['kXMod']=xmod; d['kO1Level']=lv[0]; d['kO2Level']=lv[1]; d['kNoise']=noise
    d['kEnvPitch']=ep; d['kEnvDest']=0 if ed=='both' else 1
    d['kHpf']=hpf; d['kCutoff']=cut; d['kReso']=res; d['kSlope']=1 if slope==24 else 0
    d['kEnvAmt']=ea; d['kKeyFollow']=kf; d['kVelSens']=vel
    for k,v in zip(('kFAttack','kFDecay','kFSustain','kFRelease'),fe): d[k]=v
    for k,v in zip(('kAAttack','kADecay','kASustain','kARelease'),ae): d[k]=v
    d['kLfoShape']=LFO[lfo[0]]; d['kLfoRate']=lfo[1]; d['kLfoDelay']=lfo[2]
    d['kLfoPitch'],d['kLfoPW'],d['kLfoFilter'],d['kLfoAmp']=lm
    d['kWheelPitch']=wheel[0]; d['kWheelFilter']=wheel[1]
    if eq:
        d['kEqOn']=1
        lf=eq.get('lf',(200,0)); mf=eq.get('mf',(1000,1,0)); hf=eq.get('hf',(6000,0))
        d.update(kEqLowFreq=lf[0],kEqLowGain=lf[1],kEqMidFreq=mf[0],kEqMidQ=mf[1],kEqMidGain=mf[2],kEqHighFreq=hf[0],kEqHighGain=hf[1],kEqOutput=eq.get('out',0))
    if ph: d.update(kPhOn=1,kPhRate=ph[0],kPhDepth=ph[1],kPhCenter=ph[2],kPhFeedback=ph[3],kPhStages=STG[ph[4]],kPhMix=ph[5])
    if ch: d.update(kChOn=1,kChSpeed=ch[0],kChDepth=ch[1],kChSpread=ch[2],kChIntensity=ch[3],kChMix=ch[4])
    if dl:
        d['kDlOn']=1
        if 'div' in dl: d['kDlSync']=1; d['kDlDiv']=DIV.index(dl['div'])
        else: d['kDlTime']=dl.get('t',350)
        d.update(kDlFeedback=dl.get('fb',35),kDlMix=dl.get('mix',30),kDlHpf=dl.get('hpf',100),kDlWidth=dl.get('wid',50),
                 kDlDamp=dl.get('damp',8000),kDlReso=dl.get('reso',0),kDlResoFreq=dl.get('rf',1000),kDlRatio=dl.get('ratio',0))
    return d

