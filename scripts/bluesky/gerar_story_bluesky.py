# Gera o Story 9:16 de O Peso Real no modelo aprovado por Eri (céu claro, cartão branco).
# Uso: python3 scripts/bluesky/gerar_story_bluesky.py cena.jpg "frase sem aspas" saida.jpg
import sys, os, random, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
W,H=1080,1920
cena=Image.open(sys.argv[1]).convert('RGB'); frase=sys.argv[2]; out=sys.argv[3]
F=lambda n,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
# céu: azul médio em cima, claro embaixo, brilho de sol no alto à esquerda, nuvens suaves
bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(86+(165-86)*t),int(150+(205-150)*t),int(220+(240-220)*t)))
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([60,-160,520,260],fill=255); glow=glow.filter(ImageFilter.GaussianBlur(90))
bg=Image.composite(Image.new('RGB',(W,H),(255,255,255)),bg,glow.point(lambda v:int(v*.85)))
cl=Image.new('L',(W,H),0); dc=ImageDraw.Draw(cl); random.seed(11)
def nuvem(cx,cy,s,a=200):
    for _ in range(10):
        r=int(s*random.uniform(.3,.65)); x=cx+int(s*random.uniform(-1.2,1.2)); y=cy+int(s*random.uniform(-.3,.3))
        dc.ellipse([x-r,y-int(r*.6),x+r,y+int(r*.6)],fill=a)
for cx,cy,s in [(60,1500,230),(1040,1250,200),(120,1900,300),(900,1880,320),(-40,700,170),(1100,560,160),(560,1980,260),(300,80,140)]: nuvem(cx,cy,s)
cl=cl.filter(ImageFilter.GaussianBlur(34)); bg=Image.composite(Image.new('RGB',(W,H),(250,252,255)),bg,cl)
# cartão
cw=800; pad=46; ft=F('Medium',40); lh=56
linhas=textwrap.wrap(f'\u201c{frase}\u201d',width=33)
iw=cw-2*pad; ih=int(iw*cena.height/cena.width)
hdr=104; ch=pad+hdr+22+len(linhas)*lh+30+ih+pad
card=Image.new('RGBA',(cw,ch),(0,0,0,0)); m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle([0,0,cw-1,ch-1],44,fill=255)
card.paste((255,255,255,255),(0,0),m); dk=ImageDraw.Draw(card)
ar=50; ax,ay=pad,pad
av=Image.open(os.path.join(RAIZ,'assets','bluesky','avatar.jpg')).convert('RGB').resize((2*ar,2*ar),Image.LANCZOS)
ma=Image.new('L',(2*ar,2*ar),0); ImageDraw.Draw(ma).ellipse([0,0,2*ar-1,2*ar-1],fill=255); card.paste(av,(ax,ay),ma)
dk.text((ax+2*ar+26,ay+14),'eri_costta',font=F('Bold',36),fill=(20,24,30))
dk.text((ax+2*ar+26,ay+60),'@ericostta.bsky.social',font=F('Regular',29),fill=(110,123,138))
# borboleta azul em cima, três pontos embaixo, no canto direito
b=(16,131,254); bx,by=cw-pad-30,ay+30
up=[(0,2),(-6,-12),(-18,-24),(-30,-27),(-35,-20),(-33,-6),(-24,4),(-10,8)]
lo=[(0,5),(-12,6),(-24,12),(-27,22),(-20,29),(-10,26),(-2,16)]
for asa in (up,lo):
    dk.polygon([(bx+x,by+y) for x,y in asa],fill=b); dk.polygon([(bx-x,by+y) for x,y in asa],fill=b)
for i in (-14,0,14): dk.ellipse([bx+i-5,by+48-5,bx+i+5,by+48+5],fill=(110,123,138))
y=pad+hdr+22
for l in linhas: dk.text((pad,y),l,font=ft,fill=(17,17,17)); y+=lh
y+=30
ci=cena.resize((iw,ih),Image.LANCZOS); mi=Image.new('L',(iw,ih),0); ImageDraw.Draw(mi).rounded_rectangle([0,0,iw-1,ih-1],30,fill=255); card.paste(ci,(pad,y),mi)
cx=(W-cw)//2; cy=max(120,int(H*0.5-ch/2))
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([cx,cy+8,cx+cw,cy+ch+8],44,fill=45); sh=sh.filter(ImageFilter.GaussianBlur(24))
bg=Image.composite(Image.new('RGB',(W,H),(60,90,130)),bg,sh); bg.paste(card,(cx,cy),card)
bg.save(out,quality=92); print('ok',cw,ch,cy,len(linhas))
