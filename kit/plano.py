"""Passo 4: do roteiro ao plano. Cada frase ganha a sua imagem, e entre duas imagens há uma transição."""
import re
from pathlib import Path

from .comum import fim, gravar, ler

ORIGENS = {"gravar": "você filma", "gerar": "uma IA de imagem ou vídeo faz", "código": "o programa desenha", "pronto": "arquivo que você já tem"}


def frases(texto):
    return [f.strip() for f in re.split(r"(?<=[.!?…])\s+", " ".join(texto.split())) if f.strip()]


def criar(roteiro, saida):
    fs = frases(Path(roteiro).read_text(encoding="utf-8"))
    if not fs:
        raise SystemExit("o roteiro está vazio")
    if Path(saida).exists():
        raise SystemExit(f"{saida} já existe; apague ou use outro nome")
    gravar(saida, {"cenas": [{"n": n, "fala": f, "imagem": "", "origem": "", "como_fazer": "", "arquivo": "", "texto": "", "por_que": "", "regra": "",
                              "transicao": "fim" if n == len(fs) else ""} for n, f in enumerate(fs, 1)]})
    print(f"{len(fs)} frases → {saida}. Preencha a imagem, a origem, o porquê, a regra e a transição de cada uma.")
    return 0


def conferir(arquivo, regras=None):
    cenas, erros, vistas, motivos = ler(arquivo).get("cenas", []), [], {}, {}
    ids = {r["id"] for r in ler(regras)["regras"]} if regras else None
    if not cenas:
        erros.append("o plano não tem cenas")
    for c in cenas:
        n = f"cena {c.get('n')}"
        for campo in ("fala", "imagem", "como_fazer", "por_que", "transicao"):
            if not (c.get(campo) or "").strip():
                erros.append(f"{n}: falta '{campo}'")
        if c.get("origem") not in ORIGENS:
            erros.append(f"{n}: 'origem' tem de ser uma destas: {', '.join(ORIGENS)}")
        img = (c.get("imagem") or "").lower().strip()
        if img and img in vistas:
            erros.append(f"{n}: repete a imagem da {vistas[img]}")
        vistas.setdefault(img, n)
        motivo = (c.get("por_que") or "").lower().strip()
        if motivo and motivo in motivos:
            print(f"  AVISO {n}: mesmo motivo da {motivos[motivo]}. Duas imagens com a mesma função são repetição: junte ou troque uma")
        motivos.setdefault(motivo, n)
        if ids is not None and c.get("regra") not in ids:
            erros.append(f"{n}: a regra '{c.get('regra')}' não existe nas regras do estilo")
        if len((c.get("fala") or "").split()) > 22:
            erros.append(f"{n}: frase com mais de 22 palavras; quebre em duas, cada uma com a sua imagem")
    falta = [f"cena {c['n']}: {c.get('como_fazer')}" for c in cenas if c.get("origem") == "gravar"]
    if falta:
        print("  Para você filmar:", *falta, sep="\n    - ")
    return fim(erros, f"{len(cenas)} frases, {len(cenas)} imagens")
