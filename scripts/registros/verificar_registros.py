#!/usr/bin/env python3
"""Confere registros/<serie>.csv contra as pastas fila/, publicadas/ e arquivo/.

Uso:
  python3 scripts/registros/verificar_registros.py            # só relata
  python3 scripts/registros/verificar_registros.py --corrigir # aplica as transições seguras

Transições seguras (com --corrigir):
  RESERVADA -> PUBLICADA      quando o arquivo da edição aparece em publicadas/
  reserva vencida no fim da numeração -> linha removida, número LIBERADO
    (regra "número só com publicação", Eri 08/12/2026)
  reserva vencida com número maior depois dela -> NAO_PUBLICADA (e relata)
Problemas relatados (nunca corrigidos sozinhos):
  número repetido; número pulado; duas edições automáticas no mesmo dia;
  arquivo publicado sem linha no registro; linha PUBLICADA cujo arquivo não está em publicadas/;
  arquivo na fila com data vencida.
Rodar no início da tarefa diária, antes de gerar qualquer peça.
"""
import csv, datetime, os, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REG = os.path.join(RAIZ, "registros")
HOJE = datetime.date.today().strftime("%Y%m%d")
SUFIXO = {  # série automática -> sufixo do arquivo na fila
    "circulo": "circulo", "permissao": "permissao", "cartaz": "cartaz", "citacao": "citacao",
    "bomdia": "bomdia", "cenacortada": "cenacortada", "ninguemlegenda": "ninguemlegenda",
    "porqueimporta": "porqueimporta", "cenacotidiana": "cenacotidiana",
}


def ls(p):
    p = os.path.join(RAIZ, p)
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


def main():
    corrigir = "--corrigir" in sys.argv
    pub = {p: set(ls(p)) for p in ["publicadas", "publicadas-eri", "publicadas-threads", "publicadas-manual"]}
    fila = {p: set(ls(p)) for p in ["fila", "fila-eri", "fila-threads"]}
    problemas, mudancas = [], []
    excecoes = set()
    exc_path = os.path.join(REG, "excecoes.csv")
    if os.path.exists(exc_path):
        with open(exc_path, encoding="utf-8") as f:
            excecoes = {r["arquivo"] for r in csv.DictReader(f)}

    for pasta, arqs in fila.items():
        for a in arqs:
            if a[:8].isdigit() and a[:8] < HOJE:
                problemas.append(f"fila vencida: {pasta}/{a} (mover para arquivo/fila-vencida/)")

    for nome in sorted(os.listdir(REG)):
        if not nome.endswith(".csv") or nome == "excecoes.csv":
            continue
        serie = nome[:-4]
        caminho = os.path.join(REG, nome)
        with open(caminho, encoding="utf-8") as f:
            linhas = list(csv.DictReader(f))
        campos = list(linhas[0].keys()) if linhas else None
        if campos is not None and "numero" not in campos:
            continue
        nums = [l["numero"] for l in linhas]
        for n in sorted(set(x for x in nums if nums.count(x) > 1)):
            problemas.append(f"{serie}: número repetido {n}")
        if nums:
            ints = sorted(int(n) for n in nums if n.isdigit())
            for n in range(ints[0], ints[-1] + 1):
                if n not in ints:
                    problemas.append(f"{serie}: número pulado {n:03d}")
        suf = SUFIXO.get(serie)
        if suf:
            datas = [l["data"] for l in linhas if l["estado"] in ("PUBLICADA", "RESERVADA")]
            for d in sorted(set(x for x in datas if datas.count(x) > 1)):
                problemas.append(f"{serie}: duas edições ativas na data {d}")
            registrados = {os.path.basename(l["arquivo"]) for l in linhas if l["arquivo"]}
            for a in pub["publicadas"]:
                if a.split(".")[0].endswith("_" + suf) and a not in registrados and a[:8] >= "20261016" and f"publicadas/{a}" not in excecoes:
                    problemas.append(f"{serie}: publicado sem registro: publicadas/{a}")
        # Regra "número só com publicação" (Eri, 08/12/2026): reserva vencida e não
        # publicada no FIM da numeração é liberada (a linha sai e o número volta a
        # ser o próximo). Se já houver número maior depois dela, não dá para liberar
        # sem renumerar, então fica NAO_PUBLICADA e o caso é relatado.
        liberar = []
        for l in sorted(linhas, key=lambda x: int(x["numero"]) if x["numero"].isdigit() else -1, reverse=True):
            arq = os.path.basename(l["arquivo"])
            publicado = any(arq in s for s in pub.values()) if arq else False
            if l["estado"] == "RESERVADA" and publicado:
                mudancas.append(f"{serie} {l['numero']}: RESERVADA -> PUBLICADA")
                l["estado"] = "PUBLICADA"
                l["arquivo"] = next(f"{p}/{arq}" for p, s in pub.items() if arq in s)
            elif l["estado"] == "RESERVADA" and l["data"] < HOJE:
                maiores = [x for x in linhas if x is not l and x not in liberar
                           and x["numero"].isdigit() and int(x["numero"]) > int(l["numero"])]
                if not maiores:
                    liberar.append(l)
                    mudancas.append(f"{serie} {l['numero']}: reserva vencida e não publicada, número LIBERADO para a próxima edição")
                else:
                    l["estado"] = "NAO_PUBLICADA"
                    mudancas.append(f"{serie} {l['numero']}: RESERVADA -> NAO_PUBLICADA (já existe número maior, não dá para liberar sem renumerar)")
                    problemas.append(f"{serie} {l['numero']}: reserva vencida no meio da numeração, avisar Eri")
            elif l["estado"] == "PUBLICADA" and arq and not publicado and suf:
                problemas.append(f"{serie} {l['numero']}: marcada PUBLICADA mas {arq} não está em publicadas/")
        linhas = [l for l in linhas if l not in liberar]
        if corrigir and mudancas and campos:
            with open(caminho, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=campos)
                w.writeheader()
                w.writerows(linhas)

    print(("CORRIGIDO" if corrigir else "A CORRIGIR") + f": {len(mudancas)} transições")
    for m in mudancas:
        print("  ", m)
    print(f"PROBLEMAS: {len(problemas)}")
    for p in problemas:
        print("  ", p)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
