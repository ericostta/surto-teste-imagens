# Auditoria de proporção de O Peso Real: monta a candidata ao lado de 3 referências aprovadas, mesma altura.
# Uso: python3 scripts/opesoreal/comparar_referencias.py candidata.jpg saida.jpg [ref1 ref2 ref3]
import sys, os, glob
from PIL import Image, ImageDraw
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
cand=sys.argv[1]; out=sys.argv[2]
refs=[os.path.join(RAIZ,'assets','opesoreal','referencias',r+'.jpg') for r in sys.argv[3:]] or sorted(glob.glob(os.path.join(RAIZ,'assets','opesoreal','referencias','*.jpg')))[:3]
h=700; ims=[Image.open(p).convert('RGB') for p in [cand]+refs]; ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
W=sum(i.width for i in ims)+20*len(ims); m=Image.new('RGB',(W,h+40),'white'); d=ImageDraw.Draw(m); x=0
for k,i in enumerate(ims):
    m.paste(i,(x,40)); d.text((x+8,10),'CANDIDATA' if k==0 else 'REFERENCIA '+str(k),fill=(200,0,0) if k==0 else (0,0,0)); x+=i.width+20
m.save(out,quality=88); print(out)
