"""Original, deterministic silent visual study. No audio track, no external assets."""
import math, pathlib, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H,FPS=1920,1080,30
if len(sys.argv)!=5:raise SystemExit("internal renderer only: seed duration variant output")
SEED=int(sys.argv[1]);SECONDS=int(sys.argv[2]);VARIANT=int(sys.argv[3])
if not 0<=SEED<2**64 or SECONDS not in (8,10,12) or VARIANT not in (0,1,2):raise SystemExit("invalid internal parameters")
out=pathlib.Path(sys.argv[4])
if out.suffix!=".mp4" or out.exists() or not out.parent.is_dir():raise SystemExit("new staged MP4 required")
TITLES=("BLUE TIDE","VIOLET ORBIT","AURORA PASSAGE")
TINTS=((1.0,1.0,1.0),(1.18,.87,1.08),(.83,1.16,1.04))
rng=np.random.default_rng(SEED); rr=random.Random(SEED)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);x=X/W;y=Y/H
def clamp(a): return np.clip(a,0,1)
def smooth(a):a=clamp(a);return a*a*(3-2*a)
def glow(cx,cy,sx,sy):return np.exp(-((x-cx)**2/sx**2+(y-cy)**2/sy**2))
def rgb(a):return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
# Multiscale seeded nebula, original procedural texture.
noise=np.zeros((H,W),dtype=np.float32)
for w,h,scale in [(12,7,0.48),(27,16,0.25),(72,40,0.14),(200,112,0.08),(560,315,0.05)]:
    layer=Image.fromarray((rng.random((h,w))*255).astype(np.uint8))
    noise+=np.asarray(layer.resize((W,H),Image.Resampling.BICUBIC),dtype=np.float32)/255*scale
band=np.exp(-((y-(0.74-0.48*x+0.07*np.sin(x*8)))**2)/0.022)
neb=band*clamp((noise-0.24)*2.4)
rim=glow(.63,.31,.44,.40)
base=np.stack([6+36*neb+11*rim,9+24*neb+18*rim,23+75*neb+29*rim],axis=-1)
dust=np.power(clamp((noise-.39)*2.6),1.8)*band*0.6
base += dust[...,None]*np.array([45,87,106])
space=rgb(base)
# Planet with spherical shading and soft atmosphere; native resolution.
r=177; py,px=np.mgrid[-r:r+1,-r:r+1].astype(np.float32);xx=px/r;yy=py/r
rs=xx*xx+yy*yy; mask=rs<=1; z=np.sqrt(np.maximum(0,1-rs))
light=clamp(-.58*xx-.38*yy+.72*z)
strata=.5+.3*np.sin(yy*21+1.4*np.sin(xx*4+yy*2))+.08*np.sin(yy*48)
planet=np.stack([29+light*(58+50*strata),42+light*(77+29*strata),63+light*(99+36*strata)],axis=-1)
planet=Image.fromarray(np.dstack([np.clip(planet,0,255).astype(np.uint8),np.uint8(mask*255)]),"RGBA")
# Star catalogue: stable positions; subtle real parallax over time.
stars=[(rr.random()*W,rr.random()*H,rr.choices([1,1.4,2,2.8],[60,27,10,3])[0],rr.uniform(0.25,1),rr.uniform(0,6.283)) for _ in range(360)]
# Distant sea sky and horizon.
horizon=.58; skyglow=glow(.52,horizon,.32,.28); dark=clamp(1-y)
sea=np.stack([6+18*dark+34*skyglow,18+24*dark+49*skyglow,34+45*dark+66*skyglow],axis=-1)
under=np.maximum(y-horizon,0)/(1-horizon)
sea[y>horizon]=np.stack([8+15*(1-under),18+37*(1-under),29+58*(1-under)],axis=-1)[y>horizon]
sea_bg=rgb(sea)
font_dir="/usr/share/fonts/truetype/dejavu/"
title_font=ImageFont.truetype(font_dir+"DejaVuSerif.ttf",62)
small_font=ImageFont.truetype(font_dir+"DejaVuSans.ttf",22)
def star_layer(im,t,low=False):
    d=ImageDraw.Draw(im,"RGBA")
    for sx,sy,rad,bri,phase in stars:
        px=(sx - t*(2.8+rad)*.5)%W; py=(sy+t*.5)%H
        if low and py>H*horizon-30:continue
        a=int(60+125*bri*(.8+.2*math.sin(t*.75+phase)))
        d.ellipse((px-rad,py-rad,px+rad,py+rad),fill=(208,230,255,a))
        if rad>2.5: d.line((px-5,py,px+5,py),fill=(150,209,245,60),width=1);d.line((px,py-5,px,py+5),fill=(150,209,245,60),width=1)
def text_center(d,text,y,font,fill):
    b=d.textbbox((0,0),text,font=font)
    d.text(((W-(b[2]-b[0]))/2,y),text,font=font,fill=fill)
def space_frame(t):
    im=space.copy(); star_layer(im,t); d=ImageDraw.Draw(im,"RGBA")
    cx=1330-15*t;cy=400+6*t
    # Ring plane split behind and in front of the sphere.
    box=(cx-295,cy-86,cx+295,cy+86)
    for j in range(9):
        b=(box[0]+j*3,box[1]+j*.9,box[2]-j*3,box[3]-j*.9)
        d.arc(b,180,360,fill=(139,176,210,70-j*3),width=2)
    im.paste(planet,(int(cx-r),int(cy-r)),planet)
    d=ImageDraw.Draw(im,"RGBA")
    for j in range(9):
        b=(box[0]+j*3,box[1]+j*.9,box[2]-j*3,box[3]-j*.9)
        d.arc(b,0,180,fill=(159,210,230,85-j*5),width=2)
    # An orbital travel arc; distinct from ring.
    d.arc((100,-230,1910,970),20,148,fill=(112,212,225,55),width=2)
    pulse=0.5+.5*math.sin(t*1.5); bx=420+140*t;by=670-14*t
    d.ellipse((bx-5-pulse*2,by-5-pulse*2,bx+5+pulse*2,by+5+pulse*2),fill=(217,251,255,215))
    if t<2.8:
        alpha=int(255*min(1,t/.8,max(0,(2.8-t)/.7)))
        d.text((155,780),TITLES[VARIANT],font=title_font,fill=(235,245,255,alpha))
        d.line((158,865,680,865),fill=(171,209,227,alpha),width=1)
        d.text((158,884),"A JOURNEY THROUGH THE UNIVERSE",font=small_font,fill=(204,228,239,alpha))
    return im
def bezier(a,b,c,d,n=20):
    return [( (1-u)**3*a[0]+3*(1-u)**2*u*b[0]+3*(1-u)*u*u*c[0]+u**3*d[0],
              (1-u)**3*a[1]+3*(1-u)**2*u*b[1]+3*(1-u)*u*u*c[1]+u**3*d[1]) for u in np.linspace(0,1,n)]
# Original dolphin silhouette as a continuous, hand-defined body contour.
segments=[((0,0),(50,-36),(105,-46),(155,-25)),((155,-25),(172,-24),(192,-12),(204,-8)),
((204,-8),(220,-6),(243,-8),(250,0)),((250,0),(240,7),(221,9),(206,9)),
((206,9),(174,29),(125,31),(96,18)),((96,18),(76,17),(57,9),(37,2)),
((37,2),(12,4),(-10,18),(-34,21)),((-34,21),(-17,7),(-17,-6),(-34,-19)),((-34,-19),(-13,-13),(-1,-5),(0,0))]
contour=[v for s in segments for v in bezier(*s)]
fin=[(95,-29),(76,-60),(112,-52),(133,-28)]
flipper=[(132,12),(158,19),(119,47),(107,29)]
def sea_frame(t):
    im=sea_bg.copy();star_layer(im,t,True);d=ImageDraw.Draw(im,"RGBA")
    moonx=1000+11*t;moony=260;mr=78
    d.ellipse((moonx-mr,moony-mr,moonx+mr,moony+mr),fill=(223,233,231,245))
    d.ellipse((moonx-mr+17,moony-mr+7,moonx+mr-11,moony+mr-2),fill=(191,218,221,120))
    hy=int(H*horizon)
    d.line((0,hy,W,hy),fill=(190,216,222,105),width=2)
    for i in range(76):
        u=(i+1)/76; yy0=hy+u*u*(H-hy)
        amp=1.1+10*u*u
        coords=[(j,yy0+amp*math.sin(j/(76+60*u)+t*1.8+i*.31)+amp*.3*math.sin(j*.021-t)) for j in range(-20,W+21,16)]
        a=int(15+34*u); d.line(coords,fill=(100,188,210,a),width=1+int(2*u))
        center=moonx+math.sin(t*2+i)*u*180; width=(22+160*u)*(0.4+0.6*abs(math.sin(i*1.8+t)))
        d.line((center-width,yy0,center+width,yy0),fill=(193,225,224,35+int(28*(1-u))),width=max(1,int(2*u)))
    # Dolphin leap: continuous parabola and tangent orientation, no physical claim.
    v=clamp((t-.6)/4.3); vx=460+850*v; vy=hy+45-435*4*v*(1-v)
    ang=math.atan2(-435*4*(1-2*v),850)
    sc=.82
    def tr(pt):
        a,b=pt;return (vx+sc*(a*math.cos(ang)-b*math.sin(ang)),vy+sc*(a*math.sin(ang)+b*math.cos(ang)))
    if .6<=t<=4.9:
        d.polygon([tr(pt) for pt in contour],fill=(10,31,45,250))
        d.polygon([tr(pt) for pt in fin],fill=(10,31,45,250))
        d.polygon([tr(pt) for pt in flipper],fill=(10,31,45,250))
        d.line([tr(pt) for pt in contour[:38]],fill=(133,213,223,180),width=2)
    # Ripple rings at entry and landing.
    for tx,origin in [(.6,500),(4.7,1340)]:
        u=t-tx
        if 0<u<1.8:
            for j in range(3):
                r0=max(0,20+u*65-j*15);d.ellipse((origin-r0,hy+8-r0*.18,origin+r0,hy+8+r0*.18),outline=(167,231,229,int(90*(1-u/1.8))),width=2)
    if t>4.6:
        a=int(220*min(1,(t-4.6)/.8));text_center(d,"Cosmic Love",887,title_font,(230,245,246,a))
    return im
def frame(t):
    if t<5.5: im=space_frame(t)
    elif t<6.5:im=Image.blend(space_frame(t),sea_frame(t-5.5),float(smooth(t-5.5)))
    else:im=sea_frame(t-5.5)
    f=min(1,t/.55,(12-t)/.75)
    if f<1:im=Image.blend(Image.new("RGB",(W,H),(1,4,9)),im,max(0,f))
    if VARIANT:
        rr_,gg_,bb_=im.split()
        im=Image.merge("RGB",tuple(ch.point(lambda v,k=k:min(255,int(v*k))) for ch,k in zip((rr_,gg_,bb_),TINTS[VARIANT])))
    return im
if __name__=="__main__":
    cmd=["ffmpeg","-y","-nostdin","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(FPS*SECONDS):
            im=frame(i/FPS*12/SECONDS)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(timeout=20):raise RuntimeError("ffmpeg failed")
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    print(out, out.stat().st_size)
