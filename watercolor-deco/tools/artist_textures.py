import sys
from PIL import Image, ImageOps
import numpy as np
src=sys.argv[1]; out=sys.argv[2]
B=src+'/'
def crop(n):
    im=Image.open(B+n+'.png').convert('RGB')
    return im.crop((200,200,800,800))
def tile(im):
    # seamless wrap: cross-fade the crop with a half-offset copy of itself
    a=np.asarray(im).astype(np.float32); h,w=a.shape[:2]
    def ramp(n):
        m=np.clip((1-np.abs(np.linspace(-1,1,n)))/0.5,0,1); return m*m*(3-2*m)
    mx=ramp(w)[None,:,None]; out=a*mx+np.roll(a,w//2,1)*(1-mx)
    my=ramp(h)[:,None,None]; out=out*my+np.roll(out,h//2,0)*(1-my)
    t=Image.fromarray(out.clip(0,255).astype(np.uint8))
    return t.resize((900,900),Image.LANCZOS)
def mul(im,f): return Image.fromarray(np.clip(np.asarray(im).astype(np.float32)*f,0,255).astype(np.uint8))
def toward(im,c,a):
    a_=np.asarray(im).astype(np.float32); return Image.fromarray(np.clip(a_*(1-a)+np.array(c)*a,0,255).astype(np.uint8))
jobs={
 'paint-night': mul(crop('Night'),0.62),
 'paint-teal':  mul(crop('Mud'),0.40),
 'paint-sky':   toward(crop('Day'),(232,240,242),0.55),
 'paint-dawn':  crop('Dandelion'),
 'paint-dusk':  mul(crop('Leaf'),0.55),
}
for k,im in jobs.items():
    t=tile(im); t.save(f'{out}/{k}.jpg',quality=80,optimize=True)
    print(k,np.asarray(t).reshape(-1,3).mean(0).round())
