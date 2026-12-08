#!/usr/bin/env python3
"""Migração única (08/12/2026) dos registros espalhados para registros/<serie>.csv.

Lê frases/registro-series.md, frases/registro.md e ninguem-legenda/producao/registro_producao.csv,
e classifica o estado de cada edição pelas pastas do repositório:
  PUBLICADA       arquivo da data e da série está em publicadas/ (ou publicadas-eri/, publicadas-threads/)
  NAO_PUBLICADA   arquivo ficou na fila com data vencida, ou está em arquivo/
  RESERVADA       arquivo na fila com data de hoje ou futura
  SEM_ARQUIVO     nenhum arquivo encontrado (publicação manual ou anterior à fila); confirmar com Eri
Mantém sempre a última menção de cada número. Não apaga nada.
Uso: python3 scripts/registros/migrar_registros.py [AAAAMMDD de hoje]
"""
import csv, os, re, sys, datetime

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOJE = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime("%Y%m%d")
CAMPOS = ["numero", "data", "estado", "arquivo", "texto", "origem", "observacao"]


def listar(pasta):
    p = os.path.join(RAIZ, pasta)
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


PASTAS = {k: listar(k) for k in ["fila", "fila-eri", "fila-threads", "publicadas", "publicadas-eri",
                                  "publicadas-threads", "arquivo", "arquivo/fila-vencida"]}


def iso(ddmmaaaa):
    d, m, a = ddmmaaaa.split("/")
    return f"{a}{m}{d}"


def estado_por_arquivo(data_aaaammdd, sufixos):
    """Procura AAAAMMDD_HHMM_<sufixo>.* nas pastas e devolve (estado, caminho)."""
    def acha(pasta):
        for f in PASTAS[pasta]:
            nome = f.split("_", 1)[1] if f.startswith(("fila_", "fila-eri_", "fila-threads_")) else f
            if nome.startswith(data_aaaammdd + "_") and any(nome.split(".")[0].endswith("_" + s) for s in sufixos):
                return f"{pasta}/{f}"
        for f in []:
            if f.startswith(data_aaaammdd + "_") and any(f.split(".")[0].endswith("_" + s) for s in sufixos):
                return f"{pasta}/{f}"
        return None
    for pasta in ["publicadas", "publicadas-eri", "publicadas-threads"]:
        a = acha(pasta)
        if a:
            return "PUBLICADA", a
    for pasta in ["fila", "fila-eri", "fila-threads"]:
        a = acha(pasta)
        if a:
            return ("RESERVADA" if data_aaaammdd >= HOJE else "NAO_PUBLICADA"), a
    a = acha("arquivo/fila-vencida")
    if a:
        return "NAO_PUBLICADA", a
    a = acha("arquivo")
    if a:
        return "NAO_PUBLICADA", a
    return "SEM_ARQUIVO", ""


def secoes(md):
    partes = re.split(r"\n## ", md)
    return {p.split("\n", 1)[0]: p for p in partes[1:]}


def primeiro_citado(trecho):
    m = re.search(r"[\"“]([^\"”]{6,240})[\"”]", trecho)
    return m.group(1).strip() if m else ""


def extrair(texto, padrao):
    """Devolve {numero: (data, trecho)} com a última menção de cada número."""
    out = {}
    achados = list(re.finditer(padrao, texto))
    for i, m in enumerate(achados):
        fim = achados[i + 1].start() if i + 1 < len(achados) else len(texto)
        out[m.group("n")] = (m.group("d"), texto[m.end():fim])
    return out


def ajustar(serie, r):
    """Regras de reconciliação aprovadas em 08/12/2026."""
    if serie != "frases" and r["data"] == "20261022" and r["estado"] == "SEM_ARQUIVO":
        r["estado"] = "VERIFICAR"
        r["observacao"] = (r["observacao"] + " gerada à mão em 22/10 e entregue para postagem manual; publicação não confirmada").strip()
    if r["arquivo"].startswith("arquivo/2026102"):
        r["estado"] = "VERIFICAR"
        r["observacao"] = (r["observacao"] + " arquivo movido para arquivo/ no fim do teste do n8n; publicação não confirmada").strip()
    if serie == "ninguemlegenda" and not r["data"] and "RESERVADO" in r["observacao"]:
        for f in PASTAS["fila"]:
            if f.endswith("_ninguemlegenda.png") and f[:8] >= HOJE:
                r.update(data=f[:8], estado="RESERVADA", arquivo=f"fila/{f}")
    if r["estado"] == "NAO_PUBLICADA" and r["arquivo"].startswith(("fila/", "fila-eri/", "fila-threads/")):
        r["observacao"] = (r["observacao"] + " arquivo vencido na fila; movido para arquivo/fila-vencida/").strip()
        pasta, nome = r["arquivo"].split("/", 1)
        r["arquivo"] = f"arquivo/fila-vencida/{pasta}_{nome}"
    if r["estado"] == "NAO_PUBLICADA" and r["arquivo"].startswith("arquivo/fila-vencida/") and "vencido" not in r["observacao"]:
        r["observacao"] = (r["observacao"] + " arquivo vencido na fila; movido para arquivo/fila-vencida/ em 08/12/2026").strip()
    return r


COMPLEMENTOS = {  # edições anteriores ao registro do repositório (fonte: memória, conferidas com publicadas/)
    "circulo": [("038", "20261016", "PUBLICADA", "o que você alimenta com atenção cresce"),
                ("041", "20261019", "PUBLICADA", "Você não precisa terminar tudo hoje para ter feito um bom dia")],
    "permissao": [("035", "20261016", "PUBLICADA", "fica autorizado a sentir alívio com o que acabou")],
    "cartaz": [("036", "20261016", "PUBLICADA", "hoje todo mundo parabeniza quem manda x e o ano inteiro esquece quem faz"),
               ("037", "20261017", "PUBLICADA", "hoje todo mundo condena a pobreza na timeline x mas fecha o vidro no sinal")],
    "citacao": [("034", "20261016", "PUBLICADA", "Carolina Maria de Jesus: A fome também é professora.")],
    "bomdia": [("001", "20260923", "VERIFICAR", "despertador"), ("002", "20260928", "VERIFICAR", "xícara de café"),
               ("003", "20260929", "VERIFICAR", "óculos sobre livro"), ("004", "20261004", "VERIFICAR", "chaves"),
               ("005", "20261005", "VERIFICAR", "cadeira de madeira"), ("006", "20261006", "VERIFICAR", "mochila de lona"),
               ("007", "20261007", "VERIFICAR", "regador"), ("008", "20261008", "PUBLICADA", "tênis sobre sisal"),
               ("009", "20261009", "PUBLICADA", "copo com água"), ("010", "20261010", "PUBLICADA", "caderno kraft"),
               ("011", "20261011", "PUBLICADA", "toalha dobrada"), ("012", "20261012", "PUBLICADA", "chinelos de couro"),
               ("013", "20261013", "PUBLICADA", "chapéu de palha"), ("014", "20261014", "PUBLICADA", "jarro de cerâmica"),
               ("015", "20261015", "PUBLICADA", "garrafa térmica"), ("016", "20261016", "PUBLICADA", "cesto de vime"),
               ("017", "20261017", "PUBLICADA", "tigela"), ("018", "20261018", "PUBLICADA", "novelo de lã"),
               ("019", "20261019", "PUBLICADA", "suculenta"), ("020", "20261020", "PUBLICADA", "botas de trabalho"),
               ("021", "20261021", "PUBLICADA", "guarda-chuva fechado"), ("022", "20261022", "PUBLICADA", "chaleira esmaltada"),
               ("023", "20261023", "PUBLICADA", "pão rústico"), ("024", "20261024", "PUBLICADA", "sábado sem cobrança"),
               ("025", "20261025", "PUBLICADA", "travesseiro"), ("026", "20261026", "PUBLICADA", "tapete de ioga"),
               ("027", "20261027", "PUBLICADA", "marmita de alumínio"), ("028", "20261028", "VERIFICAR", "sem registro na memória"),
               ("029", "20261029", "VERIFICAR", "sem registro na memória"), ("030", "20261030", "PUBLICADA", "copo com água"),
               ("031", "20261031", "VERIFICAR", "luvas de jardinagem"), ("032", "20261101", "VERIFICAR", "meias de lã"),
               ("033", "20261102", "PUBLICADA", "caixa de madeira"), ("034", "20261103", "PUBLICADA", "xícara verde-sálvia"),
               ("035", "20261104", "PUBLICADA", "tigela com colher (postada à mão por Eri)")],
}


def gravar(serie, linhas):
    os.makedirs(os.path.join(RAIZ, "registros"), exist_ok=True)
    tem = {r["numero"] for r in linhas}
    for n, d, e, t in COMPLEMENTOS.get(serie, []):
        if n not in tem:
            linhas.append({"numero": n, "data": d, "estado": e, "arquivo": "", "texto": t,
                           "origem": "memória do Claude", "observacao": "edição anterior ao registro do repositório"})
    linhas = [ajustar(serie, r) for r in linhas]
    for r in linhas:
        if not r["arquivo"] and r["data"]:
            est, arq = estado_por_arquivo(r["data"], [serie])
            if arq:
                r["arquivo"] = arq
                if est == "PUBLICADA":
                    r["estado"] = "PUBLICADA"
    linhas.sort(key=lambda r: r["numero"])
    with open(os.path.join(RAIZ, "registros", f"{serie}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(linhas)
    cont = {}
    for r in linhas:
        cont[r["estado"]] = cont.get(r["estado"], 0) + 1
    print(f"{serie:16} {len(linhas):3} linhas | maior {linhas[-1]['numero'] if linhas else '-'} | {cont}")


def serie_do_md(sec, sufixos, padrao, nome):
    linhas = []
    for n, (d, trecho) in extrair(sec, padrao).items():
        est, arq = estado_por_arquivo(iso(d), sufixos)
        linhas.append({"numero": n.zfill(3), "data": iso(d), "estado": est, "arquivo": arq,
                       "texto": primeiro_citado(trecho)[:240], "origem": "frases/registro-series.md",
                       "observacao": ""})
    gravar(nome, linhas)
    return linhas


def main():
    md = open(os.path.join(RAIZ, "frases", "registro-series.md"), encoding="utf-8").read()
    s = secoes(md)
    get = lambda chave: next(v for k, v in s.items() if k.startswith(chave))
    data = r"\((?P<d>\d{2}/\d{2}/\d{4})"
    circ = serie_do_md(get("Círculo"), ["circulo"], r"(?m)(?:^- |Última edição gerada: )(?P<n>\d{3}) " + data, "circulo")
    serie_do_md(get("Permissão"), ["permissao"], r"(?m)(?:^- |Última edição gerada: )(?P<n>\d{3}) " + data, "permissao")
    serie_do_md(get("Cartaz"), ["cartaz"],
                r"(?:Última edição gerada:|Edição|Anterior:|a edição) (?P<n>\d{3}) " + data, "cartaz")
    cit = get("Citação") + "\n" + "\n".join(v for k, v in s.items() if "Citação de Autoridade 035" in v)
    serie_do_md(cit, ["citacao"], r"(?:Citação(?: de Autoridade)?) (?P<n>\d{3}) " + data, "citacao")
    serie_do_md(get("BOM DIA"), ["bomdia"], r"(?m)^- (?P<n>\d{3}) " + data, "bomdia")
    cc = get("CENA CORTADA") + "\n" + "\n".join(v for k, v in s.items() if k.startswith("NINGUÉM LEGENDA, nota"))
    linhas = []
    for m in re.finditer(r"(?m)^- (?P<n>\d{3}) \| (?P<d>\d{2}/\d{2}/\d{4}) \| (?P<t>[^|]+)\|(?P<r>.*)$", cc):
        est, arq = estado_por_arquivo(iso(m.group("d")), ["cenacortada"])
        linhas = [x for x in linhas if x["numero"] != m.group("n")]
        linhas.append({"numero": m.group("n"), "data": iso(m.group("d")), "estado": est, "arquivo": arq,
                       "texto": m.group("t").strip(), "origem": "frases/registro-series.md",
                       "observacao": m.group("r").strip()[:200]})
    gravar("cenacortada", linhas)

    # Ninguém Legenda: planilha própria, conferida contra as pastas
    linhas = []
    with open(os.path.join(RAIZ, "ninguem-legenda", "producao", "registro_producao.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            num = (r.get("numero") or "").strip()
            if not num.isdigit():
                continue
            d = (r.get("data_publicacao") or r.get("data") or "").replace("-", "")
            cols = list(r.values())
            d = d or next((c.replace("-", "") for c in cols if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c or ""))), "")
            est, arq = estado_por_arquivo(d, ["ninguemlegenda"]) if d else ("SEM_ARQUIVO", "")
            antes = (r.get("estado") or cols[3] or "").strip()
            obs = f"estado na planilha antiga: {antes}"
            if antes.upper().startswith("PUBLICAD") and est != "PUBLICADA":
                obs += " (DIVERGENTE: arquivo não está em publicadas/)"
            linhas.append({"numero": num.zfill(3), "data": d, "estado": est, "arquivo": arq,
                           "texto": (cols[4] or "")[:240], "origem": "ninguem-legenda/producao/registro_producao.csv",
                           "observacao": obs})
    gravar("ninguemlegenda", linhas)

    # Frases (X e Threads): tabela de frases/registro.md
    linhas = []
    for row in open(os.path.join(RAIZ, "frases", "registro.md"), encoding="utf-8"):
        m = re.match(r"^\| (\d{3}) \| (\d{2}/\d{2}/\d{4}) \| ([^|]*)\| ([^|]*)\|", row)
        if not m:
            continue
        n, d, plat, frase = m.group(1), iso(m.group(2)), m.group(3).strip(), m.group(4).strip().strip('"')
        if "threads" in plat.lower():
            est, arq = estado_por_arquivo(d, ["surtodelucidez", "eri_costta", "frase"])
        else:
            est, arq = "SEM_ARQUIVO", ""
        linhas = [x for x in linhas if x["numero"] != n]
        linhas.append({"numero": n, "data": d, "estado": est, "arquivo": arq, "texto": frase[:240],
                       "origem": "frases/registro.md", "observacao": f"plataforma: {plat}"})
    gravar("frases", linhas)


if __name__ == "__main__":
    main()


def completar_manual(serie):
    """Séries montadas a partir da memória (porqueimporta): preenche arquivo e estado pelas pastas."""
    caminho = os.path.join(RAIZ, "registros", f"{serie}.csv")
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        est, arq = estado_por_arquivo(r["data"], [serie])
        if arq:
            r["arquivo"] = arq
            r["estado"] = est
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__" and True:
    completar_manual("porqueimporta")
