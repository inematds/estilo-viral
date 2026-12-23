"""Passo 3: a constituição do estilo. Poucas regras, cada uma com o porquê e um jeito de conferir."""
import math
from datetime import date
from pathlib import Path

from .comum import fim, gravar, ler
from .medir import MEDIDAS, medir
from .quadros import VAZIAS

MAXIMO, MEDIDAS_MIN = 10, 3


def erros_das_regras(d):
    erros, regras = [], d.get("regras", [])
    if not regras:
        erros.append("nenhuma regra")
    if len(regras) > MAXIMO:
        erros.append(f"{len(regras)} regras; o teto é {MAXIMO}. Junte ou corte: se tudo é regra, nada é regra")
    ids = [str(r.get("id")).strip().upper() for r in regras]   # R1 e r1 são a mesma
    if len(set(ids)) != len(ids):
        erros.append("há regras com o mesmo id")
    com_medida = 0
    for r in regras:
        q = r.get("id", "?")
        for c in ("regra", "por_que", "origem"):
            if not r.get(c):
                erros.append(f"{q}: falta '{c}'")
        txt = (r.get("regra") or "").lower()
        if len(txt.split()) < 9 and any(v in txt for v in VAZIAS):
            erros.append(f"{q}: \"{txt}\" diz como se sente, não o que fazer. Troque por algo que dê para reprovar olhando")
        conf = r.get("conferir") or {}
        if "medida" in conf:
            com_medida += 1
            if conf["medida"] not in MEDIDAS:
                erros.append(f"{q}: medida desconhecida '{conf['medida']}' (veja: python3 -m kit medidas)")
            if conf.get("min") is None and conf.get("max") is None:
                erros.append(f"{q}: a medida precisa de 'min' ou 'max'")
            faixa = [x for x in (conf.get("min"), conf.get("max")) if x is not None]
            if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for x in faixa):
                erros.append(f"{q}: 'min' e 'max' têm de ser números")
            elif len(faixa) == 2 and faixa[0] > faixa[1]:
                erros.append(f"{q}: o mínimo ({faixa[0]}) está maior que o máximo ({faixa[1]})")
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


def nota(arquivo, rid, comentario, nova, minimo=None, maximo=None, reprovado=None, olho=None, barra=False):
    """Um comentário seu REESCREVE uma regra. Não cria outra. Com `reprovado`, ela tem de barrar o vídeo que você rejeitou."""
    d = ler(arquivo)
    r = next((x for x in d["regras"] if x["id"] == rid), None)
    if not r:
        raise SystemExit(f"não existe a regra {rid}; as que existem: {', '.join(x['id'] for x in d['regras'])}")
    conf = dict(r.get("conferir") or {})
    if minimo is not None or maximo is not None:
        if "medida" not in conf:
            raise SystemExit(f"{rid} é conferida no olho; --min e --max só servem para regra com medida")
        conf.update({k: v for k, v in (("min", minimo), ("max", maximo)) if v is not None})
    if barra:   # a confirmação é sobre um vídeo e uma pergunta: sem os dois, a próxima conferência julgaria outra coisa
        antiga = " ".join((conf.get("olho") or "").lower().split())
        if not reprovado:
            raise SystemExit("--barra confirma que a regra barra um vídeo: diga qual em --reprovado")
        if not olho or not olho.strip() or " ".join(olho.lower().split()) == antiga:
            raise SystemExit("--barra pede a pergunta da regra nova em --olho, diferente da antiga")
    if olho is not None:
        if not olho.strip():
            raise SystemExit("--olho está vazio: escreva a pergunta que confere a regra")
        if "medida" in conf:
            raise SystemExit(f"{rid} é conferida por medida; --olho só serve para regra de olho")
        conf["olho"] = olho
    candidata = {**d, "regras": [{**x, "regra": nova, "conferir": conf} if x is r else x for x in d["regras"]]}
    if novos := [e for e in erros_das_regras(candidata) if e not in erros_das_regras(d)]:
        return fim(novos + ["nada foi gravado"], "")
    if reprovado and not Path(reprovado).is_file():
        raise SystemExit(f"não achei o vídeo rejeitado: {reprovado}")
    if reprovado and "medida" in conf:
        _, passou, texto = aplicar({"regras": [{**r, "conferir": conf}]}, medir(reprovado)["medidas"])[0]
        if passou:
            return fim([f"{rid} está frouxa: o vídeo que você rejeitou passa nela ({texto}). Aperte com --min ou --max. Nada foi gravado"], "")
        print(f"{rid} barra o vídeo rejeitado: {texto}")
    elif reprovado and not (barra and olho):
        print(f"{rid} é de olho: o programa não confere sozinho. Assista a {reprovado} e responda: {conf.get('olho')}")
        print("  Resposta não: a regra barra o vídeo. Rode de novo com --barra e com a pergunta da regra nova em --olho \"…?\".\n  Resposta sim: ela está frouxa. Mude a regra e a pergunta.")
        print("NÃO CONFERIDO: nada foi gravado")
        return 2
    registro = {"data": f"{date.today()}", "id": rid, "comentario": comentario, "antes": r["regra"], "depois": nova}
    if conf != (r.get("conferir") or {}):
        registro["conferir_antes"], registro["conferir_depois"] = r["conferir"], conf
        r["conferir"] = conf
    d.setdefault("historico", []).append(registro)
    r["regra"] = nova
    gravar(arquivo, d)
    print(f"{rid} reescrita. Continuam {len(d['regras'])} regras. Se ela tem medida, confira a faixa (--min, --max).")
    return 0
