# Sobrepõe grade numerada (a cada 5% da largura/altura) para medir proporções da figura.
# Uso: python3 scripts/opesoreal/grade.py imagem.jpg saida.jpg
import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
s=900/max(W,H); im=im.resize((int(W*s),int(H*s))); W,H=im.size
d=ImageDraw.Draw(im)
for i in range(1,20):
    x=int(W*i/20); y=int(H*i/20); c=(255,0,0) if i%2==0 else (255,160,160)
    d.line([(x,0),(x,H)],fill=c,width=1); d.line([(0,y),(W,y)],fill=c,width=1)
    d.text((x+2,2),str(i*5),fill=(255,0,0)); d.text((2,y+2),str(i*5),fill=(255,0,0))
im.save(sys.argv[2],quality=90); print(W,H)
