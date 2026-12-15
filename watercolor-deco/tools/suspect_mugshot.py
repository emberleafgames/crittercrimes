# Suspect mugshot portraits: watercolor wash + height chart scaled to each critter's real height + booking placard
import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
src='/tmp/gen4/out'; out=sys.argv[1]
FONT='/tmp/lineup/josefin600.ttf'
# key: (wash, wash mult, real height in inches, placard number or None)
C={'owl':('acorn',1.0,22,'85'),'tommy':('blueberry',1.0,9,'73617'),'tony':('beetle',1.0,18,'1999'),
   'vixcent':('egg',0.86,30,'419'),'lucy':('dandelion',0.9,34,'92168')}
W,H=600,750; INK=(60,34,16)
def fmt(inch):
    inch=round(inch*4)/4
    ft,i=divmod(inch,12)
    si=(f"{i:g}" if i else "")
    if ft and i: return f"{int(ft)}'{si}\""
    if ft: return f"{int(ft)}'"
    return f"{si}\""
def chart(floor,top,h_in):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); F=ImageFont.truetype(FONT,22)
    ppi=(floor-top)/h_in
    minor=next(m for m in (0.25,0.5,1,2) if m*ppi>=9)
    lab=next(m for m in (1,2,3,6,12) if m>=minor and m*ppi>=66)
    n=0
    while True:
        v=n*minor; y=round(floor-v*ppi)
        if y<8: break
        isl=abs(v/lab-round(v/lab))<1e-6
        a,w=(150,3) if isl else (55,1)
        d.line((0,y,W,y),fill=INK+(a,),width=w)
        if isl and n:
            for x,anc in ((10,'ls'),(W-10,'rs')): d.text((x,y-5),fmt(v),font=F,fill=INK+(190,),anchor=anc)
        n+=1
    return L.filter(ImageFilter.GaussianBlur(0.4))
def placard(num):
    w,h=190,84; P=Image.new('RGBA',(w+16,h+16),(0,0,0,0)); d=ImageDraw.Draw(P)
    sh=Image.new('L',P.size,0); ImageDraw.Draw(sh).rounded_rectangle((8,11,8+w,11+h),8,fill=150); sh=sh.filter(ImageFilter.GaussianBlur(5))
    P.paste((0,0,0,255),(0,0),sh)
    d.rounded_rectangle((8,8,8+w,8+h),8,fill=(24,22,22,255),outline=(120,110,100,255),width=2)
    for yy in range(18,8+h,8): d.line((14,yy,w+2,yy),fill=(40,38,38,255),width=1)  # letterboard grooves
    d.text((8+w/2,28),"BOOKING NO.",font=ImageFont.truetype(FONT,15),fill=(225,220,205,255),anchor='mm')
    d.text((8+w/2,60),num,font=ImageFont.truetype(FONT,38),fill=(245,240,228,255),anchor='mm')
    return P.rotate(-3,resample=Image.BICUBIC,expand=True)
for k,(b,m,h_in,num) in C.items():
    bg=Image.open(f'{src}/bg-{b}.jpg').convert('RGB').resize((750,750),Image.LANCZOS).crop((75,0,675,750))
    bg=Image.fromarray((np.asarray(bg).astype(np.float32)*m).clip(0,255).astype(np.uint8)).convert('RGBA')
    fg=Image.open(f'{src}/fig-{k}.png'); hh=round(H*0.9); fg=fg.resize((round(fg.width*hh/fg.height),hh),Image.LANCZOS)
    x=(W-fg.width)//2; y=H-hh-18
    al=np.asarray(fg)[:,:,3]; rows=np.where(al.max(1)>40)[0]; top=y+rows[0]; floor=y+rows[-1]-6
    bg.alpha_composite(chart(floor,top,h_in))
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((W/2-fg.width*0.42,H-40,W/2+fg.width*0.42,H-12),fill=90)
    sh=sh.filter(ImageFilter.GaussianBlur(9)); dark=Image.new('RGBA',(W,H),(40,25,15,0)); dark.putalpha(sh)
    bg.alpha_composite(dark); bg.alpha_composite(fg,(x,y))
    if num:
        P=placard(num); bg.alpha_composite(P,(W-P.width-12,H-P.height-10))
    bg.convert('RGB').save(f'{out}/suspect-{k}.jpg',quality=84,optimize=True)
    print(k,'top',top,'floor',floor)
