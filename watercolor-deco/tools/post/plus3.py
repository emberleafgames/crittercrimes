"""Draw the gold '+3' over the Burrow Build clip: rises off the slot as the leaf finishes its flip.
python3 plus3.py master.mp4 burrow_proj.json out.mp4"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, pj, out = sys.argv[1:4]
FONT = sys.argv[4] if len(sys.argv) > 4 else '/tmp/burrow/mock/04 Branding Kit/Fonts/limelight-latin-400-normal.ttf'
d = json.load(open(pj)); fr = d['frames']; fps = d['fps']; t0 = d['t_flip'] - 0.05
W, H = 1440, 960
def layer(t, f):
    s = t - t0
    if s < 0 or s > 1.7: return None
    a = fr[str(f)]; p0 = np.array(a['slot']); p1 = np.array(a['above'])
    rise = min(1.0, s / 1.3); e = 1 - (1 - rise) ** 2
    x, y = p0 + (p1 - p0) * (0.25 + 0.75 * e)
    sc = 0.4 + 0.75 * min(1.0, s / 0.18) - 0.15 * max(0.0, min(1.0, (s - 0.18) / 0.15))
    al = 1.0 if s < 1.35 else max(0.0, 1 - (s - 1.35) / 0.35)
    size = int(118 * sc)
    fnt = ImageFont.truetype(FONT, max(8, size))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + 4, y + 6), '+3', font=fnt, fill=(10, 6, 4, int(200 * al)), anchor='mm', stroke_width=6, stroke_fill=(10, 6, 4, int(200 * al)))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    dg.text((x, y), '+3', font=fnt, fill=(255, 205, 110, int(170 * al)), anchor='mm', stroke_width=10, stroke_fill=(255, 205, 110, int(120 * al)))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    dr.text((x, y), '+3', font=fnt, fill=(246, 200, 106, int(255 * al)), anchor='mm', stroke_width=3, stroke_fill=(70, 40, 12, int(255 * al)))
    sh.alpha_composite(glow); sh.alpha_composite(L)
    return sh
if src.endswith('.png'):
    f = int(sys.argv[5]); im = Image.open(src).convert('RGBA').resize((W, H)); l = layer(f / fps, f)
    if l: im.alpha_composite(l)
    im.convert('RGB').save(out); sys.exit()
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
f = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    l = layer(f / fps, f)
    if l:
        im = Image.frombytes('RGB', (W, H), b).convert('RGBA'); im.alpha_composite(l); b = im.convert('RGB').tobytes()
    enc.stdin.write(b); f += 1
enc.stdin.close(); enc.wait(); print('frames', f)
