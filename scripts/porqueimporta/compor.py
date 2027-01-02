# Arte final do Porque Importa (Anexo F da skill). Uso:
# python3 scripts/porqueimporta/compor.py base.jpg saida.png "DD MMM AAAA  ·  TEMA" "Manchete." "linha 1|linha 2" "NNN"
import sys
from PIL import Image, ImageDraw, ImageFont
base, saida, data_local, manchete, frase, numero = sys.argv[1:7]
contraste = '--contraste' in sys.argv[7:]  # regra 5-D: reforço na letra
rodape_escuro = '--rodape-escuro' in sys.argv[7:]  # regra 5-D: rodapé carvão com sombra clara sobre chão claro
im = Image.open(base).convert('RGB'); W,H = im.size
r = W/H; assert abs(r-0.5625)/0.5625 <= 0.01, r
im = im.resize((1080,1920), Image.LANCZOS)
d = ImageDraw.Draw(im)
I = '/usr/share/fonts/opentype/inter/'
bold = ImageFont.truetype(I+'Inter-Bold.otf', 30)
semi23 = ImageFont.truetype(I+'Inter-SemiBold.otf', 23)
semi28 = ImageFont.truetype(I+'Inter-SemiBold.otf', 28)
semi24 = ImageFont.truetype(I+'Inter-SemiBold.otf', 24)
semi20 = ImageFont.truetype(I+'Inter-SemiBold.otf', 20)
lora = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf', 70)
try: lora.set_variation_by_name('Bold')
except Exception: pass
def spaced(x, y, txt, font, fill, sp, anchor_right=False, shadow=None):
    w = sum(d.textlength(c, font=font) for c in txt) + sp*(len(txt)-1)
    if anchor_right: x = x - w
    for c in txt:
        if shadow: d.text((x, y+1.5), c, font=font, fill=shadow)
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
    return w
X = 64
spaced(X, 250, 'PORQUE IMPORTA.', bold, (22,24,28), 4)
d.rectangle([64,292,134,296], fill=(150,30,30))
spaced(X, 301, data_local, semi23, (30,32,36) if contraste else (52,54,60), 2, shadow=(236,236,232) if contraste else None)
d.text((X, 316), manchete, font=lora, fill=(22,24,28))
bb = d.textbbox((X,316), manchete, font=lora)
y = bb[3] + 2
for linha in frase.split('|'):
    if contraste: d.text((X, y+1.5), linha, font=semi28, fill=(236,236,232))
    d.text((X, y), linha, font=semi28, fill=(22,24,28) if contraste else (50,52,58)); y += 31
R = 1080-64
if rodape_escuro:
    spaced(R, 1708, '@surtodelucidez', semi24, (28,30,34), 2, True, shadow=(240,238,232))
    spaced(R, 1746, numero, semi20, (36,38,42), 3, True, shadow=(240,238,232))
else:
    spaced(R, 1708, '@surtodelucidez', semi24, (240,240,236), 2, True, shadow=(34,34,34))
    spaced(R, 1746, numero, semi20, (236,236,232), 3, True, shadow=(34,34,34))
im.save(saida)
print('ok', W, H, 'manchete bbox', bb, 'fim frase y', y)
