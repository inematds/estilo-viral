"""Passo 4: a constituição do estilo. Poucas regras, cada uma com o porquê e um jeito de conferir."""
from datetime import date

from .comum import fim, gravar, ler
from .medir import MEDIDAS, medir

MAXIMO, MEDIDAS_MIN = 10, 3


def erros_das_regras(d):
    erros, regras = [], d.get("regras", [])
    if not regras:
        erros.append("nenhuma regra")
    if len(regras) > MAXIMO:
        erros.append(f"{len(regras)} regras; o teto é {MAXIMO}. Junte ou corte: se tudo é regra, nada é regra")
    ids = [r.get("id") for r in regras]
    if len(set(ids)) != len(ids):
        erros.append("há regras com o mesmo id")
    com_medida = 0
    for r in regras:
        q = r.get("id", "?")
        for c in ("regra", "por_que", "origem"):
            if not r.get(c):
                erros.append(f"{q}: falta '{c}'")
        conf = r.get("conferir") or {}
        if "medida" in conf:
            com_medida += 1
            if conf["medida"] not in MEDIDAS:
                erros.append(f"{q}: medida desconhecida '{conf['medida']}' (veja: python3 -m kit medidas)")
            if conf.get("min") is None and conf.get("max") is None:
                erros.append(f"{q}: a medida precisa de 'min' ou 'max'")
        elif not conf.get("olho"):
            erros.append(f"{q}: 'conferir' precisa de uma medida ou de uma pergunta em 'olho'")
    if regras and com_medida < MEDIDAS_MIN:
        erros.append(f"só {com_medida} regra(s) com medida; tenha pelo menos {MEDIDAS_MIN} para o programa conferir sozinho")
    return erros


def conferir(arquivo):
    d = ler(arquivo)
    return fim(erros_das_regras(d), f"{len(d.get('regras', []))} regras, todas com porquê e jeito de conferir")


def aplicar(d, medidas):
    """Lista de (id, passou, texto) das regras com medida."""
    res = []
    for r in d["regras"]:
        c = r.get("conferir") or {}
        if "medida" not in c:
            continue
        v, mn, mx = medidas.get(c["medida"]), c.get("min"), c.get("max")
        ok = v is not None and (mn is None or v >= mn) and (mx is None or v <= mx)
        faixa = f"de {mn} a {mx}" if mn is not None and mx is not None else f"no mínimo {mn}" if mn is not None else f"no máximo {mx}"
        res.append((r["id"], ok, f"{MEDIDAS[c['medida']][0]}: {v} (pede {faixa})"))
    return res


def testar(arquivo, video):
    d = ler(arquivo)
    if e := erros_das_regras(d):
        return fim(e, "")
    res = aplicar(d, medir(video)["medidas"])
    for i, ok, t in res:
        print(f"  {'ok   ' if ok else 'FORA '} {i} {t}")
    olho = [f"{r['id']}: {r['conferir']['olho']}" for r in d["regras"] if "olho" in (r.get("conferir") or {})]
    if olho:
        print("  Confira no olho:", *olho, sep="\n    - ")
    return fim([f"{i} fora da faixa" for i, ok, _ in res if not ok], f"{len(res)} regras medidas dentro da faixa")


def nota(arquivo, rid, comentario, nova):
    """Um comentário seu REESCREVE uma regra. Não cria outra."""
    d = ler(arquivo)
    r = next((x for x in d["regras"] if x["id"] == rid), None)
    if not r:
        raise SystemExit(f"não existe a regra {rid}; as que existem: {', '.join(x['id'] for x in d['regras'])}")
    d.setdefault("historico", []).append({"data": f"{date.today()}", "id": rid, "comentario": comentario, "antes": r["regra"], "depois": nova})
    r["regra"] = nova
    gravar(arquivo, d)
    print(f"{rid} reescrita. Continuam {len(d['regras'])} regras. Se ela tem medida, ajuste a faixa em 'conferir'.")
    return 0
