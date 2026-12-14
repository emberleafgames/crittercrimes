import sys
from PIL import Image, ImageFilter, ImageDraw
import numpy as np
src=sys.argv[1]; out=sys.argv[2]
pairs={'owl':('acorn',1.0),'tommy':('blueberry',1.0),'tony':('beetle',1.0),'vixcent':('egg',0.86),'lucy':('dandelion',0.9)}
W,H=600,750
for k,(b,m) in pairs.items():
    bg=Image.open(f'{src}/bg-{b}.jpg').convert('RGB').resize((750,750),Image.LANCZOS).crop((75,0,675,750))
    bg=Image.fromarray((np.asarray(bg).astype(np.float32)*m).clip(0,255).astype(np.uint8)).convert('RGBA')
    fg=Image.open(f'{src}/fig-{k}.png'); h=round(H*0.9); fg=fg.resize((round(fg.width*h/fg.height),h),Image.LANCZOS)
    x=(W-fg.width)//2; y=H-h-18
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((W/2-fg.width*0.42,H-40,W/2+fg.width*0.42,H-12),fill=90)
    sh=sh.filter(ImageFilter.GaussianBlur(9)); dark=Image.new('RGBA',(W,H),(40,25,15,0)); dark.putalpha(sh)
    bg.alpha_composite(dark); bg.alpha_composite(fg,(x,y))
    bg.convert('RGB').save(f'{out}/suspect-{k}.jpg',quality=82,optimize=True)
