"""Installer art: island.ico + wizard images (run once; the results are committed under installer/)."""
from PIL import Image, ImageDraw, ImageFilter
import math, sys, os
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
BG0=(7,8,11); BG1=(42,34,66)
def grad(w,h,glow=(0.85,0.1),r=0.9):
    im=Image.new("RGB",(w,h),BG0); px=im.load()
    gx,gy=glow[0]*w,glow[1]*h; R=r*max(w,h)
    for y in range(h):
        for x in range(w):
            d=min(1,math.hypot(x-gx,y-gy)/R); t=(1-d)**2*0.75
            px[x,y]=tuple(int(BG0[i]+(BG1[i]-BG0[i])*t) for i in range(3))
    return im
def pill(d,cx,cy,w,simple=False):
    h=w*(0.40 if simple else 0.29); x0,y0,x1,y1=cx-w/2,cy-h/2,cx+w/2,cy+h/2
    d.rounded_rectangle([x0,y0,x1,y1],radius=h/2,fill=(16,18,24),outline=(58,60,74),width=max(1,round(w/80)))
    r=h*(0.3 if simple else 0.26); d.ellipse([x0+h*0.5-r,cy-r,x0+h*0.5+r,cy+r],fill=(167,139,250))
    if simple:
        tx0,tx1=x1-h*1.15,x1-h*0.28; th=h*0.22
        d.rounded_rectangle([tx0,cy-th,tx1,cy+th],radius=th,fill=(34,211,238))
        return
    bx=x0+w*0.33; bw=w*0.034
    for i,hh in enumerate((0.14,0.27,0.2,0.32)):
        X=bx+i*bw*1.9; d.rounded_rectangle([X,cy-h*hh,X+bw,cy+h*hh],radius=bw/2,fill=(232,234,242))
    tx0,tx1=x0+w*0.64,x1-h*0.3; th=h*0.3
    d.rounded_rectangle([tx0,cy-th,tx1,cy+th],radius=th,fill=(20,60,72))
    rr=th*0.5; d.ellipse([tx0+th-rr,cy-rr,tx0+th+rr,cy+rr],fill=(34,211,238))
def icon(sz):
    S=sz*4; im=Image.new("RGBA",(S,S),(0,0,0,0))
    bg=grad(S,S,(0.8,0.15),1.0).convert("RGBA")
    m=Image.new("L",(S,S),0); ImageDraw.Draw(m).rounded_rectangle([0,0,S-1,S-1],radius=S*0.22,fill=255)
    im.paste(bg,(0,0),m); d=ImageDraw.Draw(im)
    pill(d,S/2,S/2,S*(0.84 if sz<=40 else 0.8),simple=sz<=40)
    return im.resize((sz,sz),Image.LANCZOS)
sizes=[16,20,24,32,40,48,64,96,128,256]
ims=[icon(s) for s in sizes]
ims[-1].save(os.path.join(out,"island.ico"),sizes=[(s,s) for s in sizes],append_images=ims[:-1])
def wiz(w,h):
    W2,H2=w*2,h*2
    im=grad(W2,H2,(0.9,0.05),1.1)
    PW=W2*0.78; cy=H2*0.5
    g=Image.new("L",im.size,0); ImageDraw.Draw(g).ellipse([W2/2-PW*0.55,cy-PW*0.22,W2/2+PW*0.55,cy+PW*0.22],fill=70)
    g=g.filter(ImageFilter.GaussianBlur(W2*0.12))
    im=Image.composite(Image.new("RGB",im.size,(120,90,220)),im,g)
    pill(ImageDraw.Draw(im),W2/2,cy,PW)
    return im.resize((w,h),Image.LANCZOS)
for f in (1,1.5,2,2.5):
    wiz(round(164*f),round(314*f)).save(os.path.join(out,f"wizard-{int(f*100)}.bmp"))
    s=round(58*f); ic=icon(s); bgc=Image.new("RGB",(s,s),(32,33,40)); bgc.paste(ic,(0,0),ic); bgc.save(os.path.join(out,f"small-{int(f*100)}.bmp"))
print("art ok")
