#!/usr/bin/env python3
"""
Círculo Tipográfico v2 (modelo convexo, aprovado por Eri em 08/12/2026).

Gera o Story 1080x1920 da Série Círculo Tipográfico de @surtodelucidez:
o texto forma um CÍRCULO PERFEITO e as letras ficam CONVEXAS (efeito de
lente: o centro cresce, as bordas se curvam para dentro).

Como o círculo é garantido:
  1. O texto é quebrado em N linhas (N testado de 8 a 15).
  2. Cada linha recebe o corpo exato para que sua largura seja igual à
     corda do círculo na altura em que ela está; a entrelinha é ajustada
     para que a altura total seja igual ao diâmetro.
  3. A lente é radial e preserva a borda do círculo (r=1 continua r=1).
  4. O script MEDE o resultado: erro de largura de cada linha, corpo
     mínimo, variação de corpos, entrelinha e o contorno final da tinta
     contra o círculo. Se qualquer verificação falhar, NÃO salva a arte
     e sai com código 2: a mensagem deve ser reescrita (nunca forçar).

Uso:
  python3 generate_circulo.py "mensagem do dia..." --edicao 089 \
      --italico "calma,tudo,duas,culpa,paz" --out saida.png
  Opções: --tema vermelho|preto (padrão vermelho), --curvatura 0.35,
          --confirmo "palavra1,palavra2" (palavras fora do dicionário já conferidas)

Revisão de texto (antes de qualquer desenho; a postagem é automática):
  - travessão, espaço duplo, espaço antes de pontuação, palavra repetida em
    sequência, aspas ou parênteses desbalanceados, falta de ponto final;
  - cada letra precisa existir nas duas fontes (nada de caixinha vazia);
  - corretor ortográfico pt-BR (pyspellchecker): toda palavra desconhecida
    para a geração, a menos que esteja em references/palavras_validadas.txt
    ou seja passada em --confirmo DEPOIS de conferida pelo agente.
"""
import argparse, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "..", "assets", "fonts")
REG = os.path.join(FONTES, "InstrumentSerif-Regular.ttf")
ITA = os.path.join(FONTES, "InstrumentSerif-Italic.ttf")

W, H = 1080, 1920
D = 820            # diâmetro da área da arte (px)
TEXTO_D = 0.90     # o texto ocupa 90% do diâmetro (margem para a lente)
CY = 900           # centro vertical do círculo
SPW = 0.85         # espaço entre palavras (fração do espaço normal)
SS = 2             # supersampling

TEMAS = {
    # fundo, texto, assinatura
    "vermelho": ((255, 255, 255), (224, 22, 43), (224, 22, 43)),
    "preto": ((0, 0, 0), (245, 242, 236), (170, 166, 160)),
}

# limites de qualidade (se falhar, reescrever o texto)
ERRO_LARGURA_MAX = 0.02    # 2% do diâmetro
CORPO_MIN = 0.065          # menor corpo >= 6,5% do diâmetro (topo legível)
VARIACAO_MAX = 3.0         # maior corpo / menor corpo
LEAD_MIN, LEAD_MAX = 0.80, 1.02
CONTORNO_TOL = 0.035       # tinta não pode passar 3,5% do raio além do círculo

_fc = {}
def fonte(path, s):
    k = (path, round(s, 1))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, max(4, round(s, 1)))
    return _fc[k]

def chave(p):
    return re.sub(r"[^\wà-ÿ]", "", p.lower())

class Layout:
    def __init__(self, palavras, enfase):
        self.p = palavras
        self.enf = enfase
        self._w = {}

    def ita(self, w):
        return chave(w) in self.enf

    def largura(self, ln, s):
        fr, fi = fonte(REG, s), fonte(ITA, s)
        return (sum((fi if self.ita(w) else fr).getlength(w) for w in ln)
                + fr.getlength(" ") * SPW * (len(ln) - 1))

    def w100(self, ln):
        k = tuple(ln)
        if k not in self._w:
            self._w[k] = self.largura(ln, 100)
        return self._w[k]

def corda(R, y, h):
    c = lambda v: 2 * math.sqrt(max(R * R - v * v, 0))
    return (c(y - h / 2) + 2 * c(y) + c(y + h / 2)) / 4

def resolver(L, lay, Dt):
    R = Dt / 2; lead = 0.85; s = [Dt / len(L) / lead] * len(L)
    for _ in range(300):
        y = -Dt / 2; novo = []
        for ln, v in zip(L, s):
            h = v * lead; yc = y + h / 2; y += h
            novo.append(100 * max(corda(R, yc, h), 1) / lay.w100(ln))
        s = [0.6 * a + 0.4 * b for a, b in zip(s, novo)]
        lead = 0.6 * lead + 0.4 * (Dt / sum(s))
    return s, lead

def quebras(N, lay, Dt, hs):
    p = lay.p; n = len(p); R = Dt / 2; y = -Dt / 2; ys = []
    for h in hs:
        ys.append((y + h / 2, h)); y += h
    INF = 1e18
    T = [[INF] * (N + 1) for _ in range(n + 1)]
    B = [[0] * (N + 1) for _ in range(n + 1)]
    T[0][0] = 0
    for k in range(1, N + 1):
        yc, h = ys[k - 1]; c = corda(R, yc, h)
        for i in range(n):
            if T[i][k - 1] >= INF:
                continue
            for j in range(i + 1, min(n, i + 8) + 1):
                s = 100 * c / lay.w100(p[i:j])
                custo = math.log(s * 0.85 / h) ** 2
                if T[i][k - 1] + custo < T[j][k]:
                    T[j][k] = T[i][k - 1] + custo; B[j][k] = i
    if T[n][N] >= INF:
        return None
    L = []; j = n
    for k in range(N, 0, -1):
        i = B[j][k]; L.append(p[i:j]); j = i
    return L[::-1]

def avaliar(L, s, lead, lay, Dt):
    R = Dt / 2; y = -Dt / 2; erro = 0
    for ln, v in zip(L, s):
        h = v * lead; yc = y + h / 2; y += h
        erro = max(erro, abs(lay.largura(ln, v) - corda(R, yc, h)) / Dt)
    return {"erro": erro, "corpo_min": min(s) / Dt,
            "variacao": max(s) / min(s), "lead": lead}

def aprovado(m):
    return (m["erro"] <= ERRO_LARGURA_MAX and m["corpo_min"] >= CORPO_MIN
            and m["variacao"] <= VARIACAO_MAX and LEAD_MIN <= m["lead"] <= LEAD_MAX)

def planejar(lay, Dt):
    melhor = None
    for N in range(8, 16):
        L = quebras(N, lay, Dt, [Dt / N] * N)
        for _ in range(8):
            if not L:
                break
            s, lead = resolver(L, lay, Dt)
            m = avaliar(L, s, lead, lay, Dt)
            nota = (m["erro"] * 50 + abs(math.log(lead / 0.88)) * 3
                    + math.log(m["variacao"]) + (0 if aprovado(m) else 100))
            if melhor is None or nota < melhor[0]:
                melhor = (nota, N, L, s, lead, m)
            L = quebras(N, lay, Dt, [v * lead for v in s])
    return melhor

def mascara(L, s, lead, lay, Dt):
    Dd = D * SS; off = (D - Dt) / 2 * SS
    m = Image.new("L", (Dd, Dd), 0); d = ImageDraw.Draw(m); y = off
    for ln, v in zip(L, s):
        v2 = v * SS; h = v2 * lead
        fr, fi = ImageFont.truetype(REG, v2), ImageFont.truetype(ITA, v2)
        x = Dd / 2 - lay.largura(ln, v) * SS / 2
        for w in ln:
            f = fi if lay.ita(w) else fr
            d.text((x, y + h / 2), w, font=f, fill=255, anchor="lm")
            x += f.getlength(w) + fr.getlength(" ") * SPW
        y += h
    return m

def lente(m, k):
    a = np.asarray(m, dtype=np.float32); n = a.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    u = (xx + 0.5) / n * 2 - 1; v = (yy + 0.5) / n * 2 - 1
    r = np.sqrt(u * u + v * v)
    f = 1 - k * (1 - np.minimum(r, 1) ** 2)
    px = np.clip((u * f + 1) / 2 * n - 0.5, 0, n - 1)
    py = np.clip((v * f + 1) / 2 * n - 0.5, 0, n - 1)
    x0 = px.astype(int); y0 = py.astype(int)
    x1 = np.minimum(x0 + 1, n - 1); y1 = np.minimum(y0 + 1, n - 1)
    fx = px - x0; fy = py - y0
    out = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy)
           + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
    return Image.fromarray(out.astype(np.uint8))

def contorno(mb):
    """Maior distância da tinta ao centro, em fração do raio (deve ser <= 1 + tol)."""
    a = np.asarray(mb) > 60; n = a.shape[0]
    ys, xs = np.nonzero(a)
    if len(xs) == 0:
        return 0
    r = np.sqrt(((xs + 0.5) / n * 2 - 1) ** 2 + ((ys + 0.5) / n * 2 - 1) ** 2)
    return float(r.max())

VALIDADAS = os.path.join(AQUI, "..", "references", "palavras_validadas.txt")

def revisar_texto(texto, confirmadas):
    erros = []
    if "\u2014" in texto or "\u2013" in texto:
        erros.append("tem travessão ou meia-risca: reescreva sem eles")
    if "  " in texto:
        erros.append("espaço duplo")
    if re.search(r"\s[,.;:!?]", texto):
        erros.append("espaço antes de pontuação")
    if re.search(r"[,.;:!?](?=[^\s.\"”)])", texto):
        erros.append("falta espaço depois de pontuação")
    if not re.search(r"[.!?]$", texto):
        erros.append("o texto não termina com ponto final")
    ps = re.findall(r"[a-zà-ÿ]+", texto)
    for a, b in zip(ps, ps[1:]):
        if a == b:
            erros.append(f"palavra repetida em sequência: {a} {a}")
    for x, y in ("()", "“”"):
        if texto.count(x) != texto.count(y):
            erros.append(f"{x}{y} desbalanceados")
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        erros.append("instale: pip install fonttools --break-system-packages")
        return erros, []
    for fp in (REG, ITA):
        cm = TTFont(fp).getBestCmap()
        faltam = sorted({c for c in texto if not c.isspace() and ord(c) not in cm})
        if faltam:
            erros.append(f"letras sem desenho na fonte {os.path.basename(fp)}: {faltam}")
    duvidas = []
    try:
        from spellchecker import SpellChecker
    except ImportError:
        erros.append("instale o corretor: pip install pyspellchecker --break-system-packages")
    else:
        sp = SpellChecker(language="pt")
        validas = set()
        if os.path.exists(VALIDADAS):
            validas = {l.strip().lower() for l in open(VALIDADAS, encoding="utf-8") if l.strip() and not l.startswith("#")}
        for w in re.findall(r"[a-zà-ÿ]+", texto):
            if w not in sp and w not in validas and w not in confirmadas:
                duvidas.append(w)
    return erros, sorted(set(duvidas))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mensagem")
    ap.add_argument("--edicao", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--italico", default="", help="palavras em itálico, separadas por vírgula")
    ap.add_argument("--tema", default="vermelho", choices=TEMAS)
    ap.add_argument("--curvatura", type=float, default=0.35)
    ap.add_argument("--confirmo", default="", help="palavras fora do dicionário já conferidas, separadas por vírgula")
    a = ap.parse_args()

    texto = a.mensagem.strip().strip("“”\"").strip().lower()
    palavras = texto.split()
    if len(palavras) > 44:
        sys.exit(f"REPROVADO: {len(palavras)} palavras (máximo 44). Reescreva.")
    enfase = {chave(w) for w in a.italico.split(",") if w.strip()}
    faltando = [w for w in enfase if w not in {chave(p) for p in palavras}]
    if faltando:
        sys.exit(f"REPROVADO: palavras de itálico ausentes do texto: {faltando}")

    erros, duvidas = revisar_texto(texto, {chave(w) for w in a.confirmo.split(",") if w.strip()})
    if erros:
        sys.exit("REPROVADO NA REVISÃO: " + "; ".join(erros) + ". Corrija o texto. Nada foi salvo.")
    if duvidas:
        sys.exit("REVISÃO PENDENTE: palavras fora do dicionário: " + ", ".join(duvidas) +
                 ". Confira CADA uma (grafia, acento, hífen; na dúvida pesquise ou troque a palavra). "
                 "Só se estiver 100% correta, rode de novo com --confirmo \"" + ",".join(duvidas) + "\". Nada foi salvo.")
    print("revisão de texto: OK (pontuação, letras da fonte e ortografia)")

    lay = Layout(palavras, enfase)
    Dt = D * TEXTO_D
    nota, N, L, s, lead, m = planejar(lay, Dt)
    mb = lente(mascara(L, s, lead, lay, Dt), a.curvatura)
    rmax = contorno(mb)

    print(f"linhas: {N} | entrelinha: {lead:.2f} | corpos: {[round(v) for v in s]}")
    for ln in L:
        print("   ", " ".join(ln))
    print(f"erro de largura: {m['erro']*100:.2f}% (máx {ERRO_LARGURA_MAX*100:.0f}%) | "
          f"corpo mínimo: {m['corpo_min']*100:.1f}% (mín {CORPO_MIN*100:.1f}%) | "
          f"variação: {m['variacao']:.2f} (máx {VARIACAO_MAX}) | "
          f"contorno: {rmax:.3f} do raio (máx {1+CONTORNO_TOL:.3f})")
    if not aprovado(m) or rmax > 1 + CONTORNO_TOL:
        sys.exit("REPROVADO: o círculo não fecha com este texto. Reescreva a mensagem "
                 "(mude o comprimento das frases, troque palavras longas, evite começar ou "
                 "terminar com trechos longos) e rode de novo. Nada foi salvo.")

    fundo, cor, cor_ass = TEMAS[a.tema]
    mb = mb.resize((D, D), Image.LANCZOS)
    img = Image.new("RGB", (W, H), fundo)
    img.paste(Image.new("RGB", (D, D), cor), ((W - D) // 2, CY - D // 2), mb)
    d = ImageDraw.Draw(img)
    d.text((W / 2, CY + D / 2 + 80), "@surtodelucidez", font=fonte(REG, 34), fill=cor_ass, anchor="mm")
    d.text((W / 2, CY + D / 2 + 116), a.edicao, font=fonte(REG, 24), fill=cor_ass, anchor="mm")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # branco puro (255,255,255) com perfil sRGB embutido: evita que o app
    # reinterprete as cores e mostre o fundo acinzentado
    from PIL import ImageCms
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    img.save(a.out, icc_profile=srgb, optimize=True)
    print(f"APROVADO: salvo em {a.out}")

if __name__ == "__main__":
    main()
