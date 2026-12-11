#!/usr/bin/env python3
"""A ÚLTIMA FALA (antes CENA COTIDIANA) v2 (quadro de cinema). Story 1080x1920.

Uso:
  python3 compor_cena.py episodio.json foto.png saida.png --edicao 001

episodio.json: {"local": "Shopping, fila do Papai Noel", "hora": "17H",
                "falas": [["Criança", "..."], ["Mãe", "..."], ["Criança", "..."]]}

Layout: faixas pretas de cinema em cima e embaixo; foto do lugar (gerada
pela Kairogen, z-image-turbo, sem texto) no quadro; abertura de roteiro no
alto do quadro (gancho visual); falas como legenda de filme no terço
inferior, amarelas, com a última (a virada) em branco e maior.
Sem "ficção" na arte (decisão de Eri, 08/12/2026).
"""
import argparse, json, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageCms

W, H = 1080, 1920
BAR = 236                      # faixas de cinema (cobrem as zonas de interface do Story)
FRAME_TOP, FRAME_BOT = BAR, H - BAR
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
YEL = (247, 214, 70)
WHITE = (246, 246, 244)
GREY = (170, 170, 170)

def F(n, s): return ImageFont.truetype(FD + n, s)

def wrap(d, t, f, w):
    out, cur = [], ""
    for word in t.split():
        c = (cur + " " + word).strip()
        if cur and d.textlength(c, font=f) > w:
            out.append(cur); cur = word
        else:
            cur = c
    if cur: out.append(cur)
    return out

def legenda(d, y, linhas, f, cor):
    """Escreve linhas centralizadas com contorno escuro, como legenda de cinema."""
    lh = int(f.size * 1.22)
    for ln in linhas:
        tw = d.textlength(ln, font=f)
        x = (W - tw) / 2
        d.text((x, y), ln, font=f, fill=cor, stroke_width=4, stroke_fill=(0, 0, 0))
        y += lh
    return y

def etiqueta(img, d, y, papel, f, cor):
    """Nome da personagem numa etiqueta escura arredondada, com a cor da fala."""
    txt = " ".join(papel)          # letras espaçadas
    tw = d.textlength(txt, font=f); pw, ph = tw + 40, 44
    x0 = (W - pw) / 2
    caixa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(caixa).rounded_rectangle([x0, y, x0 + pw, y + ph], radius=22, fill=(0, 0, 0, 175))
    img.paste(Image.alpha_composite(img.convert("RGBA"), caixa).convert("RGB"))
    d = ImageDraw.Draw(img)
    d.text((W / 2, y + ph / 2), txt, font=f, fill=cor, anchor="mm")
    return y + ph

def quadro(foto):
    im = Image.open(foto).convert("RGB")
    fh = FRAME_BOT - FRAME_TOP
    esc = max(W / im.width, fh / im.height)
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = max(0, (im.height - fh) // 3)
    im = im.crop((x0, y0, x0 + W, y0 + fh))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    # grão de película
    r = random.Random(7); g = Image.new("L", im.size)
    g.putdata([128 + r.randint(-18, 18) for _ in range(im.width * im.height)])
    g = g.filter(ImageFilter.GaussianBlur(0.6))
    im = Image.blend(im, Image.merge("RGB", (g, g, g)), 0.06)
    # escurecimento no topo (abertura) e no terço inferior (legendas)
    sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
    for y in range(fh):
        t = y / fh
        a = 0
        if t < 0.22: a = int(150 * (1 - t / 0.22))
        if t > 0.50: a = max(a, int(215 * ((t - 0.50) / 0.50) ** 1.3))
        ds.line([(0, y), (W, y)], fill=a)
    return Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, sh)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episodio"); ap.add_argument("foto"); ap.add_argument("saida")
    ap.add_argument("--edicao", required=True)
    a = ap.parse_args()
    ep = json.load(open(a.episodio, encoding="utf-8"))
    img = Image.new("RGB", (W, H), (0, 0, 0))
    img.paste(quadro(a.foto), (0, FRAME_TOP))
    d = ImageDraw.Draw(img)

    # faixa de cima: só a assinatura (pedido de Eri, 08/12/2026)
    d.text((W / 2, BAR - 64), "@surtodelucidez", font=F("Inter-SemiBold.otf", 30), fill=WHITE, anchor="ma")

    # gancho: abertura de roteiro no alto do quadro
    cab = ep["local"].upper().rstrip(".")
    if ep.get("hora"): cab += ". " + ep["hora"].upper()
    fcab = F("InterDisplay-SemiBold.otf", 34)
    linhas = wrap(d, cab, fcab, W - 168)
    y = FRAME_TOP + 54
    for ln in linhas:
        d.text((84, y), ln, font=fcab, fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0)); y += 44
    d.line([(84, y + 14), (164, y + 14)], fill=YEL, width=4)

    # legendas no terço inferior, de baixo para cima
    f_fala = F("InterDisplay-SemiBold.otf", 50)
    f_vira = F("InterDisplay-Bold.otf", 60)
    blocos = []
    for i, (papel, fala) in enumerate(ep["falas"]):
        ult = i == len(ep["falas"]) - 1
        f = f_vira if ult else f_fala
        blocos.append((papel.upper(), wrap(d, fala, f, W - 150), f, WHITE if ult else YEL))
    f_papel = F("Inter-SemiBold.otf", 26)
    altura = sum(56 + len(l) * int(f.size * 1.22) + 26 for _, l, f, _ in blocos)
    y = FRAME_BOT - 70 - altura
    if y < FRAME_TOP + 520:
        raise SystemExit("REPROVADO: falas longas demais para o quadro. Encurte.")
    for papel, l, f, cor in blocos:
        y = etiqueta(img, d, y, papel, f_papel, cor)
        y = legenda(d, y + 12, l, f, cor) + 26

    # faixa de baixo: nome da série e número, fora do quadro (não disputam com as falas)
    d.text((W / 2, FRAME_BOT + 62), f"A ÚLTIMA FALA  ·  {a.edicao}", font=F("Inter-Medium.otf", 26), fill=GREY, anchor="ma")

    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    img.save(a.saida, icc_profile=srgb, optimize=True)
    print("OK", a.saida)

if __name__ == "__main__":
    main()
