import numpy as np
from PIL import Image, ImageFilter
rng=np.random.default_rng
def blur(a,r):
    im=Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)); return np.asarray(im.filter(ImageFilter.GaussianBlur(r)),dtype=np.float32)/255
def noise(w,h,scale,seed):
    r=rng(seed); small=r.random((max(2,h//scale),max(2,w//scale))).astype(np.float32)
    im=Image.fromarray((small*255).astype(np.uint8)).resize((w,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(max(1,scale*0.6)))
    a=np.asarray(im,dtype=np.float32)/255
    return (a-a.min())/(a.max()-a.min()+1e-6)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)/255
def wash(w,h,base,blooms,seed,grain=0.035,out=None,q=82):
    W,H=w//2,h//2
    c=np.ones((H,W,3),np.float32)*hexc(base)
    r=rng(seed)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for i,(col,cx,cy,rad,alpha) in enumerate(blooms):
        n1=noise(W,H,40,seed*100+i)-0.5; n2=noise(W,H,14,seed*100+i+50)-0.5
        d=np.sqrt(((xx-cx*W)/ (rad*W))**2+((yy-cy*H)/(rad*W*0.75))**2)
        d=d+n1*0.55+n2*0.12
        m=np.clip((1-d)*7,0,1)        # ragged-edge blob
        m=blur(m,1.2)
        rim=np.clip(m-blur(m,4),0,1)*2.6   # pigment pooled at the edge
        inner=noise(W,H,60,seed*7+i)*0.3+0.7   # uneven pigment inside
        a=(m*inner*alpha)[...,None]
        k=hexc(col)
        c=c*(1-a)+k*a
        c=c*(1-(rim*alpha*0.45)[...,None])
    img=Image.fromarray(np.clip(c*255,0,255).astype(np.uint8)).resize((w,h),Image.BICUBIC)
    a=np.asarray(img,dtype=np.float32)
    g=(rng(seed+999).random((h,w)).astype(np.float32)-0.5)*255*grain
    gran=(noise(w,h,4,seed+5)-0.5)*255*grain*0.8
    a=a+(g+gran)[...,None]
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(out,quality=q,optimize=False)
A='/tmp/build/assets/'
# night: box-art midnight blue with teal & indigo blooms, faint gold glow
wash(1800,1100,'#121a2f',[('#1f4f5c',.2,.3,.45,.55),('#2a2f5e',.8,.25,.5,.5),('#173d52',.55,.8,.55,.5),('#0b1222',.95,.9,.4,.6),('#3b5b7a',.35,.65,.25,.25),('#6b4a2e',.7,.6,.18,.18)],3,out=A+'wash-night.jpg')
# deep teal
wash(1800,1100,'#163944',[('#1d5560',.25,.35,.5,.5),('#10263a',.8,.7,.5,.55),('#2b6a6c',.6,.2,.3,.3),('#0f2230',.1,.9,.4,.5),('#3a5d7e',.85,.2,.3,.3)],11,out=A+'wash-teal.jpg')
# sky: pale park-sky blue, like the box art sky
wash(1800,1100,'#dfe8ea',[('#a9c4d6',.2,.25,.45,.55),('#c7d8e2',.75,.3,.5,.5),('#9cbac9',.6,.85,.45,.4),('#e9d7b8',.85,.75,.3,.35),('#b9cfdc',.35,.7,.35,.4)],21,grain=0.03,out=A+'wash-sky.jpg')
# dawn: gold & Lucy orange for the Day phase
wash(1600,600,'#d9a35c',[('#e8b86a',.2,.4,.5,.6),('#e58a3a',.8,.5,.5,.5),('#f0cf8e',.5,.2,.35,.5),('#c4743a',.95,.9,.3,.4)],31,out=A+'wash-dawn.jpg')
# dusk: brick/rust for the Bark Ranger warning
wash(1600,600,'#7a3424',[('#94442a',.25,.4,.5,.55),('#5e2419',.8,.6,.5,.55),('#a8582e',.55,.2,.3,.35)],41,out=A+'wash-dusk.jpg')
print('ok')
