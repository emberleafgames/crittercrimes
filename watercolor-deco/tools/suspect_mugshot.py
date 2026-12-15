import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import numpy as np
src='/tmp/gen4/out'; out=sys.argv[1]; keys=sys.argv[2:]
pairs={'owl':('acorn',1.0),'tommy':('blueberry',1.0),'tony':('beetle',1.0),'vixcent':('egg',0.86),'lucy':('dandelion',0.9)}
W,H=600,750
F=ImageFont.truetype('/tmp/lineup/josefin600.ttf',22)
def lineup():
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    ink=(60,34,16)
    floor=H-30; px_in=11  # pixels per inch
    i=0
    while True:
        y=floor-i*px_in
        if y<10: break
        major=i%6==0
        a=150 if i%12==0 else (110 if major else 60)
        wdt=3 if i%12==0 else (2 if major else 1)
        d.line((0,y,W,y),fill=ink+(a,),width=wdt)
        if major and i>0:
            ft,inch=divmod(i,12); t=(f"{ft}'{inch}\"" if ft else f"{inch}\"") if inch else f"{ft}'"
            for x,anc in ((10,'ls'),(W-10,'rs')):
                d.text((x,y-5),t,font=F,fill=ink+(185,),anchor=anc)
        i+=1
    return L.filter(ImageFilter.GaussianBlur(0.4))
for k in keys:
    b,m=pairs[k]
    bg=Image.open(f'{src}/bg-{b}.jpg').convert('RGB').resize((750,750),Image.LANCZOS).crop((75,0,675,750))
    bg=Image.fromarray((np.asarray(bg).astype(np.float32)*m).clip(0,255).astype(np.uint8)).convert('RGBA')
    bg.alpha_composite(lineup())
    fg=Image.open(f'{src}/fig-{k}.png'); h=round(H*0.9); fg=fg.resize((round(fg.width*h/fg.height),h),Image.LANCZOS)
    x=(W-fg.width)//2; y=H-h-18
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((W/2-fg.width*0.42,H-40,W/2+fg.width*0.42,H-12),fill=90)
    sh=sh.filter(ImageFilter.GaussianBlur(9)); dark=Image.new('RGBA',(W,H),(40,25,15,0)); dark.putalpha(sh)
    bg.alpha_composite(dark); bg.alpha_composite(fg,(x,y))
    bg.convert('RGB').save(f'{out}/suspect-{k}.jpg',quality=82,optimize=True)
