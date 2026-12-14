import sys
from PIL import Image
import numpy as np
MC=sys.argv[1]; BG=sys.argv[2]; out=sys.argv[3]
figs={'owl':'Owl Capone/OC_PNG.png','tommy':'Tommy Lucheese/Tommy_PNG.png','tony':'Tony Shellprano/Tony_Shellprano_PNG.png','vixcent':'Vixcent Mangan/Vixcent_PNG.png','lucy':'Lucy Goosiano/Lucy_Guciano.png'}
for k,f in figs.items():
    im=Image.open(MC+'/'+f).convert('RGBA'); a=np.asarray(im)[...,3]
    ys,xs=np.where(a>8); im=im.crop((xs.min()-20,ys.min()-20,xs.max()+20,ys.max()+20))
    h=900; im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
    im.save(f'{out}/fig-{k}.png',optimize=True)
    print(k,im.size)
for n in ['Acorn','Blueberry','Beetle','Egg','Dandelion','Day','Twigs','Leaf','Mud','Night','Bark','Grass']:
    t=Image.open(BG+f'/{n}.png').convert('RGB').crop((210,210,790,790)).resize((560,560),Image.LANCZOS)
    t.save(f'{out}/bg-{n.lower()}.jpg',quality=80,optimize=True)
