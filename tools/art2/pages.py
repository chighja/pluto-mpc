import json, re, os
from common import *
X0,X1=64,1215
BANDS=[17,174,324,475]      # centre y of label band above row r (0 = header)
LABELS={
 "Overtime":{"OSC":["OSCILLATOR 1","OSCILLATOR 2","OSC 2 MOD / DRIFT","VOICE"],
             "FILTER ENV":["FILTER","FILTER ENVELOPE","AMP ENVELOPE","KEYBOARD / OUTPUT"],
             "LFO MOD":["LFO","LFO DESTINATIONS","MOD WHEEL",""],
             "CHORUS DELAY":["CHORUS","CHORUS MIX","DELAY","DELAY LEVELS"],
             "REVERB":["REVERB","SHIMMER","OUTPUT",""]},
 "MicroKLONE":{"OSC":["OSCILLATOR 1","OSCILLATOR 2","MIXER / DRIVE","VOICE"],
               "FILTER":["FILTER","FILTER EG (EG1)","AMP EG (EG2)","KEYBOARD / UNISON"],
               "ARP LFO":["ARPEGGIATOR","ARP TIMING / WHEEL","LFO 1","LFO 1 DIV / LFO 2"],
               "PATCH":["VIRTUAL PATCH 1","VIRTUAL PATCH 2","VIRTUAL PATCH 3","PATCH 4 / BEND"],
               "EQ MODFX":["EQUALIZER","EQ LEVELS","MOD FX (ONE AT A TIME)","MOD FX"],
               "DELAY VERB":["DELAY","DELAY LEVELS","REVERB","REVERB / SHIMMER"]},
 "Sprocket":{"OSC":["OSCILLATOR 1","OSCILLATOR 2","OSCILLATOR 3","MIXER"],
             "FILTER":["FILTER","FILTER ENVELOPE","AMP ENVELOPE",""],
             "PLAY":["VOICE","CONTROLLERS","LFO",""],
             "EQ":["EQUALIZER","LEVELS","MID BAND",""],
             "MOD FX":["CHORUS","CHORUS MIX","PHASER","PHASER MIX"],
             "DELAY":["DELAY","STEREO / FEEDBACK","FILTER / MIX",""]},
 "Pluto":{"OSC":["OSCILLATOR 1","OSCILLATOR 2","OSC 2 MOD","PITCH ENV / OUTPUT"],
          "FILTER":["FILTER","FILTER MOD","FILTER ENVELOPE","AMP ENVELOPE"],
          "PLAY":["VOICE","STEREO / WHEEL","LFO","LFO DEPTH"],
          "EQ":["EQUALIZER","LEVELS","MID BAND",""],
          "MOD FX":["CHORUS","CHORUS MIX","PHASER","PHASER MIX"],
          "DELAY":["DELAY","STEREO / FEEDBACK","FILTER / MIX",""]},
 "Druid":{"OSC":["OSCILLATOR A","OSCILLATOR B","OSCILLATOR B TUNING","GLOBAL"],
          "FILTER":["FILTER","FILTER ENVELOPE","AMP ENVELOPE","DYNAMICS"],
          "MOD":["POLY-MOD","POLY-MOD / LFO","WHEEL-MOD","WHEEL-MOD DESTINATIONS"],
          "PLAY EQ":["PLAY","UNISON / STEREO","EQUALIZER","EQ LEVELS"],
          "MOD FX":["CHORUS","CHORUS MIX","PHASER","PHASER MIX"],
          "DELAY":["DELAY","STEREO / FEEDBACK","FILTER / MIX",""]},
}
def aline(bg,xy,fill,width=1):
    ov=Image.new("RGBA",bg.size,(0,0,0,0)); ImageDraw.Draw(ov).line(xy,fill=fill,width=width); bg.alpha_composite(ov)
def slug(n): return re.sub(r"[^a-z0-9]","",n.lower())
def rows_used(page):
    return [any(c.get("param") for c in page["controls"][r*4:r*4+4]) for r in range(4)]

# ---------------- Sprocket: arcade stripes ----------------
CREAM=(252,244,217); RED=(251,20,27); ORG=(252,125,1); YEL=(253,206,3)
def pills(width,ph,gap,colors):
    S=4; h=len(colors)*ph+(len(colors)-1)*gap
    im=Image.new("RGBA",(width*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,c in enumerate(colors):
        y=i*(ph+gap)*S; d.rounded_rectangle((0,y,width*S-1,y+ph*S-1),radius=ph*S//2,fill=tuple(c)+(255,))
    return im.resize((width,h),Image.LANCZOS)
def sprocket_page(labels,used):
    bg=Image.new("RGBA",(W,H),(21,17,13,255))
    bg.alpha_composite(vgrad(W,H,(30,23,18),(14,11,9)))
    d=ImageDraw.Draw(bg)
    for r in range(4):
        if not used[r]: continue
        y=SLOT_Y[r]
        pan=rrect((X1-X0+14,SLOT_H+10),10,(33,26,21,255),(86,60,40,255),1)
        paste(bg,pan,X0-7,y-5)
    lg=logo_img(CREAM)
    paste(bg,lg,X1-lg.width,3)
    F="exo-2-800-italic.ttf"
    for b in range(4):
        cy=BANDS[b]; lab=labels[b]
        stripe_w=(X1-X0)-(lg.width+18 if b==0 else 0)
        x=X0
        if lab:
            t=text_img(lab,F,13,CREAM,0.10); pw=t.width+30; ph=24
            plate=rrect((pw,ph),8,CREAM+(255,)); inner=rrect((pw-4,ph-4),6,(16,12,9,255)); plate.alpha_composite(inner,(2,2))
            ypl=cy-ph//2 if b else 5
            paste(bg,plate,x,ypl); paste(bg,t,x+15,ypl+(ph-t.height)//2)
            x+=pw+10
        paste(bg,pills(max(10,X0+stripe_w-x),4,2,(RED,ORG,YEL)),x,(cy-7) if b else 8)
    # wood
    WW=44
    L=wood(WW,H,3,(74,40,16),(156,92,42)); R=wood(WW,H,11,(74,40,16),(156,92,42),flip=True)
    paste(bg,L,0,0); paste(bg,R,W-WW,0)
    d=ImageDraw.Draw(bg)
    for xx,c in ((WW,CREAM),(W-WW-2,CREAM)): d.rectangle((xx,0,xx+1,H),fill=c+(255,))
    d.rectangle((WW+2,0,WW+3,H),fill=(30,16,6,255)); d.rectangle((W-WW-4,0,W-WW-3,H),fill=(30,16,6,255))
    side_badge(bg,"SPROCKET",F,CREAM,CREAM,(16,12,9),None,17,0.12)
    return bg

# ---------------- Pluto: neon modules ----------------
PUR=(176,38,255); GRN=(57,255,20)
def pluto_page(labels,used):
    bg=vgrad(W,H,(16,11,24),(7,6,10))
    arr=np.array(bg); arr[::3,:,:3]=(arr[::3,:,:3]*0.82).astype("uint8"); bg=Image.fromarray(arr,"RGBA")   # scanlines
    for r in range(4):
        if not used[r]: continue
        y=SLOT_Y[r]
        pan=vgrad(X1-X0+14,SLOT_H+10,(26,21,36),(11,9,16)); 
        m=Image.new("L",pan.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,pan.width-1,pan.height-1),radius=12,fill=255)
        pan.putalpha(m); paste(bg,pan,X0-7,y-5)
        paste(bg,rrect(pan.size,12,(0,0,0,0),(92,38,150,255),1),X0-7,y-5)
        aline(bg,(X0-1,y-4,X1+1,y-4),(255,255,255,18))
    lg=logo_img(GRN); glow(bg,lg,X1-lg.width,3,GRN,2,0.3); paste(bg,lg,X1-lg.width,3)
    F="orbitron-800-normal.ttf"; d=ImageDraw.Draw(bg)
    for b in range(4):
        cy=BANDS[b]; lab=labels[b]; xend=(X1-lg.width-18) if b==0 else X1
        if not lab:
            aline(bg,(X0,cy,xend,cy),PUR+(90,)); continue
        t=text_img(lab,F,12,GRN,0.16); ty=cy-t.height//2 if b else 15
        glow(bg,t,X0+14,ty,GRN,3,0.6); paste(bg,t,X0+14,ty)
        d.rectangle((X0,ty+t.height//2-3,X0+6,ty+t.height//2+3),fill=PUR+(255,))
        lx=X0+14+t.width+14; ly=ty+t.height//2
        d.line((lx,ly,xend-10,ly),fill=PUR+(255,),width=2); aline(bg,(lx,ly+4,xend-10,ly+4),GRN+(120,))
        d.rectangle((xend-8,ly-3,xend,ly+5),fill=GRN+(255,))
    WW=44
    L=wood(WW,H,3,(6,5,7),(84,74,92),contrast=1.2); R=wood(WW,H,11,(6,5,7),(84,74,92),flip=True,contrast=1.2)
    paste(bg,L,0,0); paste(bg,R,W-WW,0)
    d=ImageDraw.Draw(bg)
    for xx in (WW,W-WW-2): d.rectangle((xx,0,xx+1,H),fill=PUR+(255,))
    for xx in (WW+2,W-WW-4): d.rectangle((xx,0,xx+1,H),fill=GRN+(255,))
    side_badge(bg,"PLUTO",F,GRN,PUR,(8,6,10),GRN,15,0.18)
    return bg

# ---------------- Druid: lab-grade panels ----------------
BLU=(70,225,255); BLU2=(0,160,255)
def druid_page(labels,used):
    bg=vgrad(W,H,(10,17,28),(4,8,14))
    # vignette glow
    X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); v=np.clip(1-(X**2*0.6+Y**2*0.9),0,1)
    arr=np.array(bg).astype(np.float32); arr[:,:,:3]+=v[:,:,None]*np.array([4,10,16]); bg=Image.fromarray(np.clip(arr,0,255).astype("uint8"),"RGBA")
    d=ImageDraw.Draw(bg)
    for r in range(4):
        if not used[r]: continue
        y=SLOT_Y[r]; x0,x1,y0,y1=X0-7,X1+7,y-5,y+SLOT_H+5
        d.rectangle((x0,y0,x1,y1),fill=(13,24,38,255),outline=(28,60,86,255))
        for (cx,cy,sx,sy) in ((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):
            d.line((cx,cy,cx+sx*12,cy),fill=BLU+(255,),width=2); d.line((cx,cy,cx,cy+sy*12),fill=BLU+(255,),width=2)
        aline(bg,(x0+14,y0+1,x1-14,y0+1),(255,255,255,14))
    lg=logo_img(BLU); glow(bg,lg,X1-lg.width,3,BLU,2,0.3); paste(bg,lg,X1-lg.width,3)
    F="michroma-400-normal.ttf"; d=ImageDraw.Draw(bg)
    for b in range(4):
        cy=BANDS[b]; lab=labels[b]; xend=(X1-lg.width-18) if b==0 else X1
        if not lab:
            d.line((X0,cy,xend,cy),fill=(28,70,100,255),width=1); continue
        t=text_img(lab,F,11,(205,238,255),0.14); ty=cy-t.height//2 if b else 15
        led=Image.new("RGBA",(14,14),(0,0,0,0)); ImageDraw.Draw(led).ellipse((3,3,10,10),fill=BLU+(255,)); glow(bg,led,X0,ty+t.height//2-7,BLU,3,1.0); paste(bg,led,X0,ty+t.height//2-7)
        paste(bg,t,X0+20,ty)
        lx=X0+20+t.width+14; ly=ty+t.height//2
        d.line((lx,ly,xend-8,ly),fill=(40,110,160,255),width=1); d.line((xend-8,ly-5,xend-8,ly+5),fill=BLU+(255,),width=2)
    WW=44
    L=wood(WW,H,3,(116,72,32),(212,156,86)); R=wood(WW,H,11,(116,72,32),(212,156,86),flip=True)
    paste(bg,L,0,0); paste(bg,R,W-WW,0); d=ImageDraw.Draw(bg)
    for xx in (WW,W-WW-2): d.rectangle((xx,0,xx+1,H),fill=BLU+(255,))
    for xx in (WW+2,W-WW-4): d.rectangle((xx,0,xx+1,H),fill=(26,14,6,255))
    side_badge(bg,"DRUID",F,BLU,BLU2,(5,9,16),BLU,13,0.22)
    return bg

# ---------------- MicroKLONE: compact graphite panel with brushed-silver cheeks ----------------
ORN=(255,106,30); ORN2=(255,176,60)
def metal(w,h,seed,flip=False):
    rng=np.random.default_rng(seed); xs=np.convolve(rng.normal(size=w+8),np.hanning(5)/2.5,mode="same")[:w]
    ys=rng.normal(size=(h,w))*0.25
    v=0.62+0.12*xs[None,:]+0.05*ys; e=np.linspace(0,1,w)[None,:]
    if flip: e=e[:,::-1]
    v=v*(0.78+0.22*e)
    g=np.clip(v*255,0,255); return Image.fromarray(np.dstack([g,g+2,g+8,np.full_like(g,255)]).clip(0,255).astype("uint8"),"RGBA")
def micro_page(labels,used):
    bg=vgrad(W,H,(40,42,47),(22,23,27))
    arr=np.array(bg).astype(np.float32); rng=np.random.default_rng(7); arr[:,:,:3]+=np.repeat(rng.normal(size=(H,1,1))*2.0,W,axis=1); bg=Image.fromarray(np.clip(arr,0,255).astype("uint8"),"RGBA")
    d=ImageDraw.Draw(bg)
    for r in range(4):
        if not used[r]: continue
        y=SLOT_Y[r]; x0,x1,y0,y1=X0-7,X1+7,y-5,y+SLOT_H+5
        d.rectangle((x0,y0,x1,y1),fill=(27,28,32,255),outline=(86,88,96,255))
        aline(bg,(x0+1,y0+1,x1-1,y0+1),(255,255,255,26)); aline(bg,(x0+1,y1,x1-1,y1),(0,0,0,120))
        d.rectangle((x0,y0,x0+5,y1),fill=ORN+(255,))
    lg=logo_img((236,236,240)); glow(bg,lg,X1-lg.width,3,ORN,2,0.25); paste(bg,lg,X1-lg.width,3)
    F="michroma-400-normal.ttf"; d=ImageDraw.Draw(bg)
    for b in range(4):
        cy=BANDS[b]; lab=labels[b]; xend=(X1-lg.width-18) if b==0 else X1
        if not lab:
            d.line((X0,cy,xend,cy),fill=(70,72,80,255),width=1); continue
        t=text_img(lab,F,11,(232,232,236),0.14); ty=cy-t.height//2 if b else 15
        d.rectangle((X0,ty+t.height//2-4,X0+8,ty+t.height//2+4),fill=ORN+(255,))
        paste(bg,t,X0+18,ty)
        lx=X0+18+t.width+14; ly=ty+t.height//2
        d.line((lx,ly,xend-8,ly),fill=(120,122,130,255),width=1); d.line((xend-8,ly-4,xend-8,ly+4),fill=ORN+(255,),width=2)
    WW=44
    paste(bg,metal(WW,H,3),0,0); paste(bg,metal(WW,H,9,True),W-WW,0); d=ImageDraw.Draw(bg)
    for xx in (WW,W-WW-2): d.rectangle((xx,0,xx+1,H),fill=ORN+(255,))
    for xx in (WW+2,W-WW-4): d.rectangle((xx,0,xx+1,H),fill=(10,10,12,255))
    side_badge(bg,"MICROKLONE",F,ORN2,(120,122,130),(20,21,24),ORN,12,0.2)
    return bg
# ---------------- Overtime: black panel, blue pinstripes, cream lettering, walnut cheeks ----------------
OBB=(34,92,168); OBB2=(84,150,230); CRM=(236,230,214)
def overtime_page(labels,used):
    bg=vgrad(W,H,(20,21,25),(10,11,14))
    d=ImageDraw.Draw(bg)
    for r in range(4):
        if not used[r]: continue
        y=SLOT_Y[r]; x0,x1,y0,y1=X0-7,X1+7,y-5,y+SLOT_H+5
        d.rectangle((x0,y0,x1,y1),fill=(16,17,21,255),outline=(44,60,86,255))
        aline(bg,(x0+1,y0+1,x1-1,y0+1),(255,255,255,18))
        d.rectangle((x0,y1-3,x1,y1-2),fill=OBB+(255,)); d.rectangle((x0,y1,x1,y1),fill=OBB2+(255,))
    lg=logo_img(CRM); paste(bg,lg,X1-lg.width,3)
    F="exo-2-800-normal.ttf"; d=ImageDraw.Draw(bg)
    for b in range(4):
        cy=BANDS[b]; lab=labels[b]; xend=(X1-lg.width-18) if b==0 else X1
        if not lab:
            d.line((X0,cy,xend,cy),fill=OBB+(255,),width=2); continue
        t=text_img(lab,F,11,CRM,0.16); ty=cy-t.height//2 if b else 15
        paste(bg,t,X0,ty)
        lx=X0+t.width+14; ly=ty+t.height//2
        d.rectangle((lx,ly-3,xend-6,ly-2),fill=OBB+(255,)); d.rectangle((lx,ly+1,xend-6,ly+1),fill=OBB2+(255,))
    WW=44
    L=wood(WW,H,5,(48,28,14),(128,82,44),contrast=1.1); R=wood(WW,H,13,(48,28,14),(128,82,44),flip=True,contrast=1.1)
    paste(bg,L,0,0); paste(bg,R,W-WW,0); d=ImageDraw.Draw(bg)
    for xx in (WW,W-WW-2): d.rectangle((xx,0,xx+1,H),fill=(8,8,10,255))
    for xx in (WW+2,W-WW-4): d.rectangle((xx,0,xx+1,H),fill=OBB+(255,))
    side_badge(bg,"OVERTIME",F,CRM,OBB2,(10,11,14),OBB,13,0.22)
    return bg
PAGE_FN={"Overtime":overtime_page,"Sprocket":sprocket_page,"Pluto":pluto_page,"Druid":druid_page,"MicroKLONE":micro_page}

