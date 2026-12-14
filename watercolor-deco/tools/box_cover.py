import sys
from PIL import Image
D=sys.argv[1]; out=sys.argv[2]; lw,lx,ly=[float(a) for a in sys.argv[3:6]]
art=Image.open(D+'/V5/Cover V5.jpg').convert('RGBA'); W,H=art.size
b=Image.open(D+'/Border.png').resize((W,H),Image.LANCZOS); art.alpha_composite(b)
lg=Image.open(D+'/Logo.png'); w=round(W*lw); lg=lg.resize((w,round(w*lg.height/lg.width)),Image.LANCZOS)
art.alpha_composite(lg,(round(W*lx),round(H*ly)))
art.convert('RGB').save(out,quality=92)
