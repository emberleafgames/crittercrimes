import numpy as np
from PIL import Image, ImageFilter
w,h=1800,90
r=np.random.default_rng(7)
def n1d(n,scale,seed):
    a=np.random.default_rng(seed).random(n//scale+3)
    x=np.linspace(0,len(a)-3,n); i=x.astype(int); f=x-i; f=f*f*(3-2*f)
    return a[i]*(1-f)+a[i+1]*f
y=40+(n1d(w,120,1)-.5)*34+(n1d(w,30,2)-.5)*12+(n1d(w,7,3)-.5)*3
yy=np.arange(h)[:,None]
m=np.clip((yy-y[None,:])*1.2,0,1)
im=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
L=Image.new('L',(w,h),255); out=Image.merge('RGBA',(L,L,L,im)); out.save('/tmp/build/assets/edge-top.png',optimize=False)
im.transpose(Image.FLIP_TOP_BOTTOM)
print('ok')
