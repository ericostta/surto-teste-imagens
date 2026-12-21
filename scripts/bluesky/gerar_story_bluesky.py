# Gera o Story 9:16 do Bluesky (O Peso Real): python3 gerar_story_bluesky.py cena.jpg "frase" saida.jpg
import sys, random, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
cena=Image.open(sys.argv[1]).convert('RGB'); frase=sys.argv[2]; out=sys.argv[3]
# ceu
bg=Image.new('RGB',(W,H))
d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; c=(int(74+(150-74)*t),int(144+(200-144)*t),int(226+(240-226)*t)); d.line([(0,y),(W,y)],fill=c)
cl=Image.new('L',(W,H),0); dc=ImageDraw.Draw(cl); random.seed(7)
def nuvem(cx,cy,s):
    for _ in range(9):
        r=int(s*random.uniform(.35,.7)); x=cx+int(s*random.uniform(-1.1,1.1)); y=cy+int(s*random.uniform(-.25,.25))
        dc.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=235)
for cx,cy,s in [(80,1780,260),(980,1820,280),(540,1900,300),(-20,1100,200),(1100,1000,210),(150,260,150),(930,180,170),(560,90,120)]: nuvem(cx,cy,s)
cl=cl.filter(ImageFilter.GaussianBlur(28))
bg=Image.composite(Image.new('RGB',(W,H),(255,255,255)),bg,cl)
# cartao
cw=780; pad=34
F=lambda n,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s)
ft=F('Medium',38) if True else None
try: ft=F('Medium',38)
except: ft=F('Regular',38)
linhas=[]
for par in [f'\u201c{frase}\u201d']:
    linhas+=textwrap.wrap(par,width=34)
iw=cw-2*pad; ih=int(iw*cena.height/cena.width)
hdr=96; th=len(linhas)*52
ch=pad+hdr+18+th+26+ih+pad
card=Image.new('RGBA',(cw,ch),(0,0,0,0)); m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle([0,0,cw-1,ch-1],38,fill=255)
card.paste((255,255,255,255),(0,0),m); dk=ImageDraw.Draw(card)
# avatar iniciais
ax,ay,ar=pad,pad,40
import os
av=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','bluesky','avatar.jpg')).convert('RGB').resize((2*ar,2*ar),Image.LANCZOS)
ma=Image.new('L',(2*ar,2*ar),0); ImageDraw.Draw(ma).ellipse([0,0,2*ar-1,2*ar-1],fill=255); card.paste(av,(ax,ay),ma)
dk.text((ax+2*ar+20,ay+10),'Eri Costta',font=F('Bold',34),fill=(11,15,20))
dk.text((ax+2*ar+20,ay+52),'@ericostta.bsky.social',font=F('Regular',27),fill=(110,123,138))
# borboleta e pontos
bx,by=cw-pad-110,ay+38
b=(16,131,254)
dk.polygon([(bx-2,by+2),(bx-30,by-20),(bx-30,by-6),(bx-20,by+6)],fill=b); dk.polygon([(bx+2,by+2),(bx+30,by-20),(bx+30,by-6),(bx+20,by+6)],fill=b)
dk.ellipse([bx-31,by-24,bx-17,by-4],fill=b); dk.ellipse([bx+17,by-24,bx+31,by-4],fill=b)
dk.polygon([(bx-2,by+4),(bx-22,by+8),(bx-14,by+22)],fill=b); dk.polygon([(bx+2,by+4),(bx+22,by+8),(bx+14,by+22)],fill=b)
for i in range(3): dk.ellipse([cw-pad-36+i*14-4,by-4,cw-pad-36+i*14+4,by+4],fill=(110,123,138))
y=pad+hdr+18
for l in linhas: dk.text((pad,y),l,font=ft,fill=(16,38,74)); y+=52
y+=26
ci=cena.resize((iw,ih),Image.LANCZOS); mi=Image.new('L',(iw,ih),0); ImageDraw.Draw(mi).rounded_rectangle([0,0,iw-1,ih-1],26,fill=255)
card.paste(ci,(pad,y),mi)
# sombra leve e posicao
sh=Image.new('L',(W,H),0); cx=(W-cw)//2; cy=int(H*0.53-ch/2)
ImageDraw.Draw(sh).rounded_rectangle([cx,cy+10,cx+cw,cy+ch+10],38,fill=70); sh=sh.filter(ImageFilter.GaussianBlur(22))
bg=Image.composite(Image.new('RGB',(W,H),(40,70,110)),bg,sh)
bg.paste(card,(cx,cy),card)
bg.save(out,quality=92); print(cw,ch,cy,len(linhas))
