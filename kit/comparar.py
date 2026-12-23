"""Passo 1: o que separa os vídeos que deram certo dos que falharam? Pista, nunca prova."""
from pathlib import Path
from statistics import median

from .comum import gravar
from .medir import MEDIDAS, medir_pasta

MINIMO = 5


def separacao(a, b):
    """De -1 a 1: compara cada vídeo de um grupo com cada um do outro. 0 = misturados; 1 = 'a' sempre maior."""
    if not a or not b:
        return 0.0
    return sum((x > y) - (x < y) for x in a for y in b) / (len(a) * len(b))


def comparar(bons, ruins):
    linhas = []
    for m, (nome, casas) in MEDIDAS.items():
        a = [v["medidas"][m] for v in bons if v["medidas"].get(m) is not None]
        b = [v["medidas"][m] for v in ruins if v["medidas"].get(m) is not None]
        if not a or not b:
            continue
        s = separacao(a, b)
        poucos = min(len(a), len(b)) < MINIMO
        leitura = "poucos vídeos" if poucos else "pista forte" if abs(s) >= .6 else "pista fraca" if abs(s) >= .33 else "não separa"
        linhas.append({"medida": m, "nome": nome, "deram_certo": round(median(a), casas), "falharam": round(median(b), casas),
                       "separacao": round(s, 2), "leitura": leitura, "faixa_certo": [min(a), max(a)]})
    return sorted(linhas, key=lambda x: -abs(x["separacao"]))


def relatorio(linhas, nb, nr):
    t = ["# O que separa os dois grupos", "", f"{nb} vídeos que deram certo × {nr} que falharam. Valor do meio (mediana) de cada grupo.", "",
         "| medida | deram certo | falharam | separação | leitura |", "|---|---|---|---|---|"]
    t += [f"| {x['nome']} | {x['deram_certo']} | {x['falharam']} | {x['separacao']:+.2f} | {x['leitura']} |" for x in linhas]
    t += ["", "**Leia como pista.** Tema, título, dia e sorte também mudam o resultado. Com 13 medidas e poucos vídeos, uma ou outra",
          "vai parecer importante por acaso. Por isso o próximo passo é perguntar o porquê, olhando os quadros."]
    if min(nb, nr) < MINIMO:
        t += ["", f"**Poucos vídeos:** use pelo menos {MINIMO} em cada grupo (o ideal é perto de 20 no total)."]
    return "\n".join(t) + "\n"


def executar(pasta):
    p = Path(pasta)
    bons = medir_pasta(p / "deram-certo", p / "medidas-deram-certo.json")
    ruins = medir_pasta(p / "falharam", p / "medidas-falharam.json")
    linhas = comparar(bons, ruins)
    gravar(p / "comparacao.json", linhas)
    texto = relatorio(linhas, len(bons), len(ruins))
    (p / "comparacao.md").write_text(texto, encoding="utf-8")
    print(texto)
    return linhas
