import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from common import *
S=4
def _grid(n):
    y,x=np.mgrid[0:n,0:n].astype(np.float32); return x-(n-1)/2,y-(n-1)/2
def _poly_alpha(mask): return Image.fromarray((np.clip(mask,0,1)*255).astype("uint8"),"L")

class KnobTheme:
    """arc: gradient stops; track colour; body painter; pointer; ticks."""
    def __init__(s,name,arc,track,tick,pointer,pointer_w,body,rim_glow=None,ring=(36,41)):
        s.name,s.arc,s.track,s.tick,s.pointer,s.pw,s.body,s.rim_glow,s.ring=name,arc,track,tick,pointer,pointer_w,body,rim_glow,ring

def body_cream(n):
    X,Y=_grid(n); r=np.hypot(X,Y)/(n/2/S*S)   # r in px*S -> normalise to 1 at body edge below
    R=29*S; rr=np.hypot(X,Y)/R
    img=np.zeros((n,n,4),np.float32)
    shade=1-0.38*np.clip(rr,0,1)**2.2; hl=np.exp(-(((X+8*S)**2+(Y+10*S)**2)/(2*(14*S)**2)))*0.28
    base=np.array([238,226,196],np.float32); edge=np.array([160,140,100],np.float32)
    col=edge[None,None,:]+(base-edge)[None,None,:]*shade[:,:,None]; col=col+255*hl[:,:,None]*0.6
    ang=np.arctan2(Y,X); ridge=(np.sin(ang*36)*0.5+0.5); rim=(rr>0.72)&(rr<1.0)
    col=np.where(rim[:,:,None],col*(0.82+0.18*ridge[:,:,None]),col)
    a=np.clip((1.0-rr)*R/ (S*0.8),0,1)
    outl=(rr>0.95)&(rr<1.0); col=np.where(outl[:,:,None],col*0.45,col)
    img[:,:,:3]=np.clip(col,0,255); img[:,:,3]=a*255
    # recessed centre cap
    cap=rr<0.42; img[:,:,:3]=np.where(cap[:,:,None],np.clip(col*0.9+10,0,255),img[:,:,:3])
    capr=(rr>0.40)&(rr<0.44); img[:,:,:3]=np.where(capr[:,:,None],img[:,:,:3]*0.6,img[:,:,:3])
    return Image.fromarray(img.astype("uint8"),"RGBA")
def body_gloss(n,rim=(176,38,255)):
    X,Y=_grid(n); R=29*S; rr=np.hypot(X,Y)/R
    img=np.zeros((n,n,4),np.float32)
    shade=1-0.55*np.clip(rr,0,1)**1.6
    col=np.array([30,27,36],np.float32)[None,None,:]*shade[:,:,None]+4
    hl=np.exp(-(((X+6*S)**2+(Y+12*S)**2)/(2*(11*S)**2)))*0.55
    col=col+np.array([200,200,255],np.float32)[None,None,:]*hl[:,:,None]*0.35
    ringm=(rr>0.90)&(rr<1.0); col=np.where(ringm[:,:,None],np.array(rim,np.float32)[None,None,:]*0.75,col)
    inner=(rr>0.84)&(rr<0.90); col=np.where(inner[:,:,None],col*0.4,col)
    a=np.clip((1.0-rr)*R/(S*0.8),0,1)
    img[:,:,:3]=np.clip(col,0,255); img[:,:,3]=a*255
    return Image.fromarray(img.astype("uint8"),"RGBA")
def body_brushed(n,rim=(70,200,255)):
    X,Y=_grid(n); R=29*S; rr=np.hypot(X,Y)/R; ang=np.arctan2(Y,X)
    rng=np.random.default_rng(5)
    noise=np.interp(rr*200,np.arange(200),rng.normal(size=200))*0.05
    cone=0.5+0.5*np.cos(2*(ang-0.9))   # two opposite highlights
    lum=0.46+0.34*cone+noise-0.10*np.clip(rr,0,1)
    col=np.stack([lum*224,lum*230,lum*240],-1)
    edge=(rr>0.93); col=np.where(edge[:,:,None],col*0.45,col)
    bevel=(rr>0.80)&(rr<0.93); col=np.where(bevel[:,:,None],col*(0.85+0.3*(0.5+0.5*np.cos(ang+2.2)))[:,:,None],col)
    a=np.clip((1.0-rr)*R/(S*0.8),0,1)
    img=np.zeros((n,n,4),np.float32); img[:,:,:3]=np.clip(col,0,255); img[:,:,3]=a*255
    return Image.fromarray(img.astype("uint8"),"RGBA")


def body_micro(n):
    X,Y=_grid(n); R=29*S; rr=np.hypot(X,Y)/R; ang=np.arctan2(Y,X)
    img=np.zeros((n,n,4),np.float32)
    shade=1-0.35*np.clip(rr,0,1)**2.0; hl=np.exp(-(((X+9*S)**2+(Y+11*S)**2)/(2*(13*S)**2)))*0.22
    col=np.array([26,27,31],np.float32)[None,None,:]+np.array([44,46,52],np.float32)[None,None,:]*shade[:,:,None]+255*hl[:,:,None]*0.5
    knurl=0.5+0.5*np.sin(ang*48); rim=(rr>0.62)&(rr<0.93)
    col=np.where(rim[:,:,None],col*(0.78+0.34*knurl[:,:,None]),col)
    silver=(rr>=0.93)&(rr<1.0); sv=190+40*np.cos(ang-0.9)
    col=np.where(silver[:,:,None],np.stack([sv,sv+4,sv+10],-1),col)
    cap=rr<0.40; col=np.where(cap[:,:,None],col*0.82+6,col)
    capr=(rr>0.38)&(rr<0.42); col=np.where(capr[:,:,None],col*0.55,col)
    img[:,:,:3]=np.clip(col,0,255); img[:,:,3]=np.clip((1.0-rr)*R/(S*0.8),0,1)*255
    return Image.fromarray(img.astype("uint8"),"RGBA")

def ring_layers(theme,n):
    c=n//2; r0,r1=theme.ring
    X,Y=_grid(n); rr=np.hypot(X,Y)/S
    ring=((rr>=r0)&(rr<=r1)).astype(np.float32)
    # antialias edges
    ring=np.clip(np.minimum(rr-r0,r1-rr)*S/1.0+0.5,0,1)
    ang=(np.degrees(np.arctan2(X,-Y)))   # clock angle, cw from top, -180..180
    t=np.clip((ang+135)/270,0,1)
    colors=np.zeros((n,n,3),np.float32)
    for i in range(3):
        xs=np.linspace(0,1,len(theme.arc)); colors[:,:,i]=np.interp(t,xs,[c_[i] for c_ in theme.arc])
    inrange=(ang>=-135.5)&(ang<=135.5)
    return ring*inrange, colors, ang
def knob_strip(theme,bipolar,frames=127,size=90):
    n=size*S; body=theme.body(n)
    ring,colors,ang=ring_layers(theme,n); r0,r1=theme.ring
    c=n/2
    # track + ticks (static)
    static=Image.new("RGBA",(n,n),(0,0,0,0))
    tr=np.zeros((n,n,4),np.float32); tr[:,:,:3]=np.array(theme.track,np.float32); tr[:,:,3]=ring*255
    static.alpha_composite(Image.fromarray(tr.astype("uint8"),"RGBA"))
    d=ImageDraw.Draw(static)
    for i in range(11):
        a=math.radians(-135+270*i/10); r_a,r_b=(r1+2.2)*S,(r1+4.4)*S
        d.line((c+r_a*math.sin(a),c-r_a*math.cos(a),c+r_b*math.sin(a),c-r_b*math.cos(a)),fill=tuple(theme.tick)+(255,),width=int(1.3*S))
    static.alpha_composite(body)
    # arc mask via pieslice
    out=Image.new("RGBA",(size,size*frames),(0,0,0,0))
    colimg=Image.fromarray(np.dstack([colors,np.full((n,n),255,np.float32)]).astype("uint8"),"RGBA")
    ringa=Image.fromarray((ring*255).astype("uint8"),"L")
    glowhalo=theme.rim_glow
    for f in range(frames):
        v=f/(frames-1); a=-135+270*v
        pie=Image.new("L",(n,n),0); pd=ImageDraw.Draw(pie)
        if bipolar:
            lo,hi=(min(0,a),max(0,a))
        else: lo,hi=-135,a
        if hi-lo>0.2: pd.pieslice((0,0,n-1,n-1),lo-90,hi-90,fill=255)
        m=Image.fromarray((np.array(pie).astype(np.float32)*np.array(ringa).astype(np.float32)/255).astype("uint8"),"L")
        layer=colimg.copy(); layer.putalpha(m)
        fr=static.copy()
        if glowhalo and hi-lo>0.2:
            g=layer.filter(ImageFilter.GaussianBlur(3*S)); ga=g.split()[3].point(lambda x:int(x*0.55)); g.putalpha(ga)
            tmp=Image.new("RGBA",(n,n),(0,0,0,0)); tmp.alpha_composite(g); tmp.alpha_composite(static); fr=tmp
        fr.alpha_composite(layer)
        # centre mark for bipolar
        d2=ImageDraw.Draw(fr)
        if bipolar:
            rr0,rr1=(r0-2.5)*S,(r1+1.5)*S
            d2.line((c,c-rr1,c,c-rr0),fill=tuple(theme.tick)+(255,),width=int(1.6*S))
        # pointer
        pa=math.radians(a); p0,p1=7*S,25*S
        px0,py0,px1,py1=c+p0*math.sin(pa),c-p0*math.cos(pa),c+p1*math.sin(pa),c-p1*math.cos(pa)
        if theme.name=="pluto":
            gl=Image.new("RGBA",(n,n),(0,0,0,0)); ImageDraw.Draw(gl).line((px0,py0,px1,py1),fill=tuple(theme.pointer)+(255,),width=int(theme.pw*S*2))
            gl=gl.filter(ImageFilter.GaussianBlur(2.2*S)); fr.alpha_composite(gl)
        d2=ImageDraw.Draw(fr); d2.line((px0,py0,px1,py1),fill=tuple(theme.pointer)+(255,),width=int(theme.pw*S))
        rr=theme.pw*S/2
        for (qx,qy) in ((px0,py0),(px1,py1)): d2.ellipse((qx-rr,qy-rr,qx+rr,qy+rr),fill=tuple(theme.pointer)+(255,))
        out.alpha_composite(fr.resize((size,size),Image.LANCZOS),(0,f*size))
    return out

KNOBS={
 "sprocket":KnobTheme("sprocket",[(251,20,27),(252,125,1),(253,206,3)],(58,42,36),(235,222,190),(140,30,16),2.6,body_cream),
 "pluto":KnobTheme("pluto",[(176,38,255),(120,90,255),(57,255,20)],(48,30,66),(150,90,200),(57,255,20),2.0,body_gloss,rim_glow=True),
 "microklone":KnobTheme("microklone",[(255,70,20),(255,140,30),(255,214,80)],(52,34,28),(215,208,198),(255,238,225),2.6,body_micro),
 "druid":KnobTheme("druid",[(0,150,255),(70,225,255),(190,245,255)],(24,48,68),(150,215,240),(10,22,46),2.8,body_brushed,rim_glow=True),
}

# ---------------- faders (248 x 36 per frame) ----------------
def fader_strip(name,frames=127):
    w,h=248,36; out=Image.new("RGBA",(w,h*frames),(0,0,0,0))
    cfg={"sprocket":dict(slot=(30,20,16),fill=[(251,20,27),(252,125,1),(253,206,3)],cap_top=(250,240,214),cap_bot=(196,176,132),mark=(200,50,20),capw=22,rim=(70,44,30)),
         "pluto":dict(slot=(10,8,14),fill=[(176,38,255),(57,255,20)],cap_top=(48,44,58),cap_bot=(12,12,16),mark=(57,255,20),capw=20,rim=(176,38,255)),
         "microklone":dict(slot=(16,16,18),fill=[(255,70,20),(255,150,30),(255,214,80)],cap_top=(222,224,228),cap_bot=(120,124,132),mark=(255,90,30),capw=22,rim=(30,30,34)),
         "druid":dict(slot=(10,22,36),fill=[(0,150,255),(120,235,255)],cap_top=(236,240,246),cap_bot=(128,136,150),mark=(10,22,46),capw=22,rim=(40,50,64))}[name]
    for f in range(frames):
        v=f/(frames-1); cx=11+226*v
        im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
        ty=h/2*S; th=5*S
        d.rounded_rectangle((3*S,ty-th/2-1*S,w*S-3*S,ty+th/2+1*S),radius=3*S,fill=(0,0,0,150))
        d.rounded_rectangle((4*S,ty-th/2,w*S-4*S,ty+th/2),radius=2.5*S,fill=cfg["slot"]+(255,))
        # fill gradient up to cap
        x1=cx*S
        if x1>6*S:
            for xi in range(int(4*S),int(x1),S//2):
                t=(xi-4*S)/max(1,(w*S-8*S)); c=grad3(cfg["fill"],t)
                d.rectangle((xi,ty-th/2+S*0.6,xi+S//2,ty+th/2-S*0.6),fill=tuple(int(q) for q in c)+(255,))
        # tick marks under the slot
        for i in range(11):
            tx=(11+226*i/10)*S; d.line((tx,ty+5*S,tx,ty+7.2*S),fill=cfg["rim"]+(200,) if name!="pluto" else (110,60,160,255),width=int(0.9*S))
        # cap
        cw,ch=cfg["capw"],28
        capim=Image.new("RGBA",(cw*S,ch*S),(0,0,0,0)); cd=ImageDraw.Draw(capim)
        cd.rounded_rectangle((0,0,cw*S-1,ch*S-1),radius=5*S,fill=cfg["rim"]+(255,))
        top,bot=cfg["cap_top"],cfg["cap_bot"]
        for yy in range(ch*S-2*S):
            c=lerp(top,bot,yy/(ch*S-2*S))
            cd.line((1*S,1*S+yy,cw*S-1*S,1*S+yy),fill=tuple(int(q) for q in c)+(255,))
        mask=Image.new("L",capim.size,0); ImageDraw.Draw(mask).rounded_rectangle((S,S,cw*S-S-1,ch*S-S-1),radius=4*S,fill=255)
        capim.putalpha(Image.fromarray(np.maximum(np.array(capim.split()[3]),0)))
        cd.rounded_rectangle((0,0,cw*S-1,ch*S-1),radius=5*S,outline=cfg["rim"]+(255,),width=int(1.2*S))
        cd.line((cw*S/2,5*S,cw*S/2,ch*S-5*S),fill=cfg["mark"]+(255,),width=int(2*S))
        if name=="sprocket":
            for k in (-1,1): cd.line((cw*S/2+k*5*S,6*S,cw*S/2+k*5*S,ch*S-6*S),fill=(120,100,70,255),width=int(0.9*S))
        sh=Image.new("RGBA",(cw*S+8*S,ch*S+8*S),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((4*S,6*S,cw*S+4*S,ch*S+6*S),radius=5*S,fill=(0,0,0,120))
        sh=sh.filter(ImageFilter.GaussianBlur(1.5*S)); im.alpha_composite(sh,(int(cx*S-cw*S/2-4*S),int(ty-ch*S/2-2*S+0)))
        im.alpha_composite(capim,(int(cx*S-cw*S/2),int(ty-ch*S/2)))
        out.alpha_composite(im.resize((w,h),Image.LANCZOS),(0,f*h))
    return out

# ---------------- toggles (64 x 32) ----------------
def toggle_imgs(name):
    cfg={"sprocket":dict(on=[(251,20,27),(253,150,1)],off=(48,34,28),knob=(246,236,208),line=(90,60,40)),
         "pluto":dict(on=[(120,20,200),(190,70,255)],off=(16,14,22),knob=(60,255,30),line=(176,38,255)),
         "microklone":dict(on=[(220,60,18),(255,150,40)],off=(22,22,26),knob=(226,228,232),line=(120,120,128)),
         "druid":dict(on=[(0,120,210),(60,200,255)],off=(14,26,42),knob=(230,236,244),line=(40,110,160))}[name]
    res={}
    for st in ("on","off"):
        w,h=64,32; im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((2*S,3*S,62*S,29*S),radius=13*S,fill=(0,0,0,140))
        if st=="on":
            for yy in range(int(4*S),int(28*S)):
                c=lerp(cfg["on"][1],cfg["on"][0],(yy-4*S)/(24*S)); d.line((4*S,yy,60*S,yy),fill=tuple(int(q) for q in c)+(255,))
            m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle((3*S,3*S,61*S,29*S),radius=13*S,fill=255)
            base=im.copy(); d=ImageDraw.Draw(base)
            im=Image.new("RGBA",im.size,(0,0,0,0)); im.alpha_composite(Image.composite(base,Image.new("RGBA",im.size,(0,0,0,0)),m))
            d=ImageDraw.Draw(im); d.rounded_rectangle((3*S,3*S,61*S,29*S),radius=13*S,outline=tuple(cfg["on"][1])+(255,),width=int(1.3*S))
            kx=46
        else:
            d.rounded_rectangle((3*S,3*S,61*S,29*S),radius=13*S,fill=cfg["off"]+(255,),outline=cfg["line"]+(255,),width=int(1.3*S))
            kx=18
        kn=cfg["knob"] if (name!="pluto" or st=="on") else (150,120,190)
        d.ellipse(((kx-10)*S,6*S,(kx+10)*S,26*S),fill=(0,0,0,110))
        d.ellipse(((kx-10)*S,5*S,(kx+10)*S,25*S),fill=tuple(kn)+(255,),outline=(0,0,0,120),width=int(1*S))
        d.ellipse(((kx-6)*S,8*S,(kx+4)*S,14*S),fill=(255,255,255,70))
        res[st]=im.resize((w,h),Image.LANCZOS)
    return res

# ---------------- segment buttons ----------------
def seg_img(name,state,w,label,fontfile="exo-2-800-normal.ttf"):
    h=40
    cfg={"sprocket":dict(on=[(253,150,1),(251,60,20)],off=[(62,46,38),(36,26,22)],on_text=(40,16,8),off_text=(205,190,160),edge_on=(255,206,60),edge_off=(90,66,48),r=6),
         "pluto":dict(on=[(190,70,255),(120,20,200)],off=[(24,22,32),(10,9,14)],on_text=(255,255,255),off_text=(150,130,180),edge_on=(57,255,20),edge_off=(80,50,110),r=5),
         "microklone":dict(on=[(255,150,40),(225,65,18)],off=[(52,54,60),(30,31,35)],on_text=(30,10,4),off_text=(205,208,214),edge_on=(255,214,90),edge_off=(96,98,106),r=4),
         "druid":dict(on=[(90,210,255),(0,130,220)],off=[(22,36,54),(12,22,36)],on_text=(4,14,30),off_text=(150,185,210),edge_on=(190,245,255),edge_off=(40,80,110),r=4)}[name]
    im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    top,bot=cfg["on"] if state=="on" else cfg["off"]
    edge=cfg["edge_on"] if state=="on" else cfg["edge_off"]
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle((1*S,1*S,w*S-1*S-1,h*S-1*S-1),radius=cfg["r"]*S,fill=255)
    gr=Image.new("RGBA",im.size)
    gd=ImageDraw.Draw(gr)
    for yy in range(h*S): gd.line((0,yy,w*S,yy),fill=tuple(int(q) for q in lerp(top,bot,yy/(h*S)))+(255,))
    im.alpha_composite(Image.composite(gr,Image.new("RGBA",im.size,(0,0,0,0)),m))
    d=ImageDraw.Draw(im); d.rounded_rectangle((1*S,1*S,w*S-1*S-1,h*S-1*S-1),radius=cfg["r"]*S,outline=tuple(edge)+(255,),width=int(1.4*S))
    d.line((cfg["r"]*S+2*S,3*S,w*S-cfg["r"]*S-2*S,3*S),fill=(255,255,255,70 if state=="on" else 25),width=int(1.2*S))
    # text
    size=15*S; f=font(fontfile,size)
    while f.getlength(label)>(w-8)*S and size>8*S: size-=S; f=font(fontfile,size)
    col=cfg["on_text"] if state=="on" else cfg["off_text"]
    d.text((w*S/2,h*S/2+0.5*S),label,font=f,fill=tuple(col)+(255,),anchor="mm")
    return im.resize((w,h),Image.LANCZOS)
