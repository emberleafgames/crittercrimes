import sys, json, subprocess, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
src, pj, out = sys.argv[1:4]
d = json.load(open(pj)); fr = d['frames']; ticks = d['ticks']; fps = d['fps']
SHIFT = d.get('box_shift', 22)   # v2 Fence json had the box 22 px low; v3+ jsons are exact
W, H = 1440, 960; Q = 4
dec = subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
    '-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',out], stdin=subprocess.PIPE)
gold = np.array([255,200,95], np.float32)/255
def glowmap(k):
    m = Image.new('L', (W//Q, H//Q), 0); dr = ImageDraw.Draw(m)
    box = k['box']; cx = sum(p[0] for p in box)/4; cy = sum(p[1] for p in box)/4
    pts = [((cx+(x-cx)*1.12)/Q, (cy-SHIFT+(y-cy)*1.05)/Q) for x, y in box]
    dr.polygon(pts, fill=255)
    big = m.filter(ImageFilter.MaxFilter(3)); small = m.filter(ImageFilter.MinFilter(3))
    ring = np.asarray(big, np.float32)/255 - np.asarray(small, np.float32)/255
    ring = np.asarray(Image.fromarray((ring*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)/255
    halo = np.asarray(big.filter(ImageFilter.GaussianBlur(6)), np.float32)/255
    core = ring
    # die
    dm = Image.new('L', (W//Q, H//Q), 0)
    if 'die' in k:
      x, y = k['die']; ImageDraw.Draw(dm).ellipse([(x-60)/Q,(y-60)/Q,(x+60)/Q,(y+60)/Q], fill=255)
    dh = np.asarray(dm.filter(ImageFilter.GaussianBlur(7)), np.float32)/255
    return halo, core, dh
cache = {}
i = 0
while True:
    b = dec.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = i/fps
    k = fr.get(str(i)) or fr[str(max(int(j) for j in fr if int(j) <= i))]
    # box glow: fades in at 0.6s, gentle pulse, flashes at each tick
    base = min(1, max(0, (t-0.6)/0.4)) * (0.55 + 0.15*math.sin((t-0.6)*2*math.pi/1.2))
    flash = sum(math.exp(-((t-(tk-0.15))/0.22)**2) for tk in ticks)
    a_box = base + 0.6*flash
    a_die = 0.0 if 'die' not in fr['0'] else 0.55*sum(math.exp(-((t-tk)/0.25)**2) for tk in ticks)
    if a_box > 0.01 or a_die > 0.01:
        halo, core, dh = glowmap(k)
        up = lambda g: np.asarray(Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)/255
        g = up(halo*0.5*a_box + dh*a_die); r = up(np.clip(core*1.6,0,1)*min(1,a_box*1.3))
        f = im.astype(np.float32)/255
        f = 1-(1-f)*(1-g[..., None]*gold*0.8)
        ring_col = np.array([0.98,0.66,0.12], np.float32)
        f = f*(1-r[..., None]*0.9) + ring_col*r[..., None]*0.9
        im = (f*255).clip(0,255).astype(np.uint8)
    enc.stdin.write(im.tobytes()); i += 1
enc.stdin.close(); enc.wait(); print('frames', i)
