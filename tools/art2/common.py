import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
_HERE=os.path.dirname(os.path.abspath(__file__))
FD=os.path.join(_HERE,"..","fonts")+os.sep
W,H=1280,628
SLOT_X=[64,355,646,937]; SLOT_Y=[45,196,346,497]; SLOT_W,SLOT_H=278,107
def font(name,px): return ImageFont.truetype(FD+name,int(px))
def text_img(txt,fontfile,height,color,tracking=0.08,S=4):
    """cap-height-ish sized text image (RGBA) with tracking."""
    f=font(fontfile,height*S/0.72)
    adv=[f.getlength(c)+tracking*height*S for c in txt]
    w=int(sum(adv))+60; h=int(height*S*2.2)
    m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m); x=30
    for c,a in zip(txt,adv): d.text((x,int(height*S*0.5)),c,font=f,fill=255); x+=a
    bb=m.getbbox(); m=m.crop(bb)
    r=1/S; m=m.resize((max(1,int(m.width*r)),max(1,int(m.height*r))),Image.LANCZOS)
    im=Image.new("RGBA",m.size,tuple(color)+(0,)); im.putalpha(m); return im
def paste(bg,im,x,y): bg.alpha_composite(im,(int(x),int(y)))
def glow(bg,im,x,y,col,r=4,k=1.0):
    a=im.split()[3]; pad=r*3
    g=Image.new("RGBA",(im.width+2*pad,im.height+2*pad),tuple(col)+(0,))
    m=Image.new("L",g.size,0); m.paste(a,(pad,pad)); m=m.filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(min(255,v*k*1.6)))
    g.putalpha(m); paste(bg,g,x-pad,y-pad)
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
def grad3(stops,t):
    t=min(max(t,0),1); n=len(stops)-1; i=min(int(t*n),n-1); return lerp(stops[i],stops[i+1],t*n-i)
def logo_img(color,height=28):
    lg=Image.open(os.path.join(_HERE,"..","..","branding","big1990-logo.png")).convert("RGBA").crop((120,470,1175,688))
    a=np.array(lg); lum=a[:,:,:3].max(axis=2)
    a[:,:,3]=np.clip((lum.astype(int)-12)*8,0,255).astype("uint8"); a[:,:,0],a[:,:,1],a[:,:,2]=color
    lg=Image.fromarray(a); lg=lg.crop(lg.getbbox())
    return lg.resize((int(height*lg.width/lg.height),height),Image.LANCZOS)
def wood(w,h,seed,dark,light,flip=False,contrast=1.0):
    rng=np.random.default_rng(seed)
    cols=rng.normal(size=(w*3,)); k=np.hanning(5); k/=k.sum()
    base=np.convolve(cols,k,mode="same")[:w]; fine=np.convolve(rng.normal(size=w),np.hanning(3)/1.5,mode="same")
    yy=np.linspace(0,1,h)[:,None]
    wob=np.sin(yy*6.0+rng.uniform(0,6))*0.6+np.sin(yy*17+rng.uniform(0,6))*0.25
    xs=np.arange(w)[None,:]
    rings=np.sin((xs+wob*3.0+base[None,:]*1.5)*0.9)*0.5+0.5
    v=0.55*rings+0.25*(base[None,:]*0.5+0.5)+0.2*(fine[None,:]*0.5+0.5)
    v=np.clip((v-0.5)*contrast+0.5,0,1)
    dk=np.array(dark);lt=np.array(light)
    img=dk[None,None,:]*(1-v[:,:,None])+lt[None,None,:]*v[:,:,None]
    streak=(rng.random((h,w))<0.004); img=img*(1-0.25*streak[:,:,None])
    e=np.linspace(0,1,w)[None,:]
    if flip: e=e[:,::-1]
    img=img*(0.74+0.26*e[:,:,None])
    return Image.fromarray(np.clip(img,0,255).astype("uint8"),"RGB").convert("RGBA")
def vgrad(w,h,top,bot,alpha=255):
    t=np.linspace(0,1,h)[:,None,None]
    a=np.array(top)[None,None,:]*(1-t)+np.array(bot)[None,None,:]*t
    a=np.repeat(a,w,axis=1)
    out=np.dstack([a,np.full((h,w,1),alpha)]).astype("uint8"); return Image.fromarray(out,"RGBA")
def rrect(size,r,fill,outline=None,ow=1,S=4):
    im=Image.new("RGBA",(size[0]*S,size[1]*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,size[0]*S-1,size[1]*S-1),radius=r*S,fill=tuple(fill),outline=tuple(outline) if outline else None,width=ow*S)
    return im.resize(size,Image.LANCZOS)
def side_badge(bg,label,fontfile,col_text,col_rim,col_plate,glowc=None,h_text=17,tracking=0.12,pw=36,rim=2):
    wm=text_img(label,fontfile,h_text,col_text,tracking).rotate(90,expand=True)
    ph=wm.height+40; S=4
    pl=Image.new("RGBA",(pw*S,ph*S),(0,0,0,0)); d=ImageDraw.Draw(pl)
    d.rounded_rectangle((0,0,pw*S-1,ph*S-1),radius=9*S,fill=tuple(col_rim)+(255,))
    d.rounded_rectangle((rim*S,rim*S,pw*S-1-rim*S,ph*S-1-rim*S),radius=(9-rim)*S,fill=tuple(col_plate)+(255,))
    pl=pl.resize((pw,ph),Image.LANCZOS); px=(44-pw)//2; py=(H-ph)//2
    sh=Image.new("RGBA",(pw+8,ph+8),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((2,2,pw+3,ph+3),9,fill=(0,0,0,150))
    paste(bg,sh.filter(ImageFilter.GaussianBlur(2)),px-2,py); paste(bg,pl,px,py)
    tx,ty=px+(pw-wm.width)//2,py+(ph-wm.height)//2
    if glowc: glow(bg,wm,tx,ty,glowc,3,0.7)
    paste(bg,wm,tx,ty)
