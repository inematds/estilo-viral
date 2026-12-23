"""Passo 4: do roteiro ao plano. Cada frase ganha a sua imagem, e entre duas imagens há uma transição."""
import math
import re
from pathlib import Path

from .comum import VIDEOS, fim, gravar, ler
from .montar import FOTOS, segundos_da_fala

ORIGENS = {"gravar": "você filma", "gerar": "uma IA de imagem ou vídeo faz", "código": "o programa desenha", "pronto": "arquivo que você já tem"}

FORMAS = {"imagem": "uma imagem parada; o `montar` faz a aproximação lenta", "vídeo": "uma cena com movimento, em geral mais cara"}


def forma(c):
    """'imagem' (padrão) ou 'vídeo'; quem escreve sem acento ou em maiúscula também é entendido."""
    v = str(c.get("gerar_como") or "imagem").strip().lower()
    return "vídeo" if v == "video" else v


def frases(texto):
    return [f.strip() for f in re.split(r"(?<=[.!?…])\s+", " ".join(texto.split())) if f.strip()]


def criar(roteiro, saida):
    fs = frases(Path(roteiro).read_text(encoding="utf-8"))
    if not fs:
        raise SystemExit("o roteiro está vazio")
    if Path(saida).exists():
        raise SystemExit(f"{saida} já existe; apague ou use outro nome")
    gravar(saida, {"cenas": [{"n": n, "fala": f, "imagem": "", "origem": "", "gerar_como": "", "como_fazer": "", "arquivo": "", "texto": "", "por_que": "", "regra": "",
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
        if c.get("origem") == "gerar" and forma(c) not in FORMAS:
            erros.append(f"{n}: 'gerar_como' tem de ser imagem ou vídeo")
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
    gera = [f"cena {c['n']} ({forma(c)}): {c.get('imagem')}" for c in cenas if c.get("origem") == "gerar"]
    if gera:
        print("  Para gerar com IA (o `pedidos` escreve o texto de cada uma):", *gera, sep="\n    - ")
    return fim(erros, f"{len(cenas)} frases, {len(cenas)} imagens")


def pedido_da_cena(c):
    """O texto para colar em qualquer gerador. Sem marca, sem opção de um serviço só."""
    video = forma(c) == "vídeo"
    linhas = [("Vídeo" if video else "Imagem") + " vertical 9:16 (1080 x 1920), uma cena só.",
              f"O que aparece: {c['imagem'].strip()}", f"Como fazer: {c['como_fazer'].strip()}", f"O que a pessoa tem de entender: {c['por_que'].strip()}"]
    if video:
        linhas.append(f"Duração: {math.ceil(segundos_da_fala(c['fala']))} segundos ou mais, em uma tomada, sem corte. A ação começa no primeiro segundo.")
    return "\n".join(linhas + ["Deixe o alto e o pé da imagem calmos: a manchete e a legenda entram ali depois.",
                               "Sem letras, números, legendas, logotipos ou marca d'água. Sem o rosto de pessoa conhecida e sem personagem ou marca de outra empresa."])


def pedidos(arquivo):
    """Um pedido pronto por cena 'gerar'. O kit não chama gerador nenhum: você escolhe, gera, guarda com o nome indicado e roda de novo."""
    d, pasta = ler(arquivo), Path(arquivo).resolve().parent
    cenas = [c for c in d.get("cenas", []) if c.get("origem") == "gerar"]
    if not cenas:
        print("nenhuma cena do plano tem a origem 'gerar'")
        return 0
    erros = [f"cena {c.get('n')}: falta '{k}'" for c in cenas for k in ("fala", "imagem", "como_fazer", "por_que") if not (c.get(k) or "").strip()]
    erros += [f"cena {c.get('n')}: 'gerar_como' tem de ser imagem ou vídeo" for c in cenas if forma(c) not in FORMAS]
    if erros:
        return fim(erros, "")
    destino, faltam, mudou = pasta / "geradas", [], False
    destino.mkdir(exist_ok=True)
    for c in cenas:
        tipos = VIDEOS if forma(c) == "vídeo" else FOTOS
        if a := c.get("arquivo"):
            if (pasta / a).is_file() and Path(a).suffix.lower() in tipos:
                continue
            print(f"  cena {c['n']}: {a} " + (f"não serve, a cena pede {forma(c)}" if (pasta / a).is_file() else "não existe mais") + "; refiz o pedido")
        prontos = sorted(f for f in destino.glob(f"cena-{c['n']}.*") if f.is_file() and f.suffix.lower() in tipos)
        if prontos:
            c["arquivo"], mudou = f"geradas/{prontos[0].name}", True
            print(f"  cena {c['n']}: usei {c['arquivo']}")
        else:
            faltam.append(c)
    if mudou:
        gravar(arquivo, d)
    if not faltam:
        print("APROVADO: todas as cenas geradas têm arquivo no plano")
        return 0
    texto = ["# Pedidos para gerar", "", "Cole cada um no gerador que você usa. Veja o preço antes de gerar."]
    for c in faltam:
        nome = f"cena-{c['n']}" + (".mp4" if forma(c) == "vídeo" else ".png")
        texto += ["", f"## Cena {c['n']} → salvar como `geradas/{nome}`", "", "```", pedido_da_cena(c), "```"]
    (pasta / "pedidos.md").write_text("\n".join(texto) + "\n", encoding="utf-8")
    videos = sum(forma(c) == "vídeo" for c in faltam)
    print(f"{pasta / 'pedidos.md'}: {len(faltam) - videos} imagem(ns) e {videos} vídeo(s) para gerar.")
    print(f"Guarde os arquivos em {destino}, com o nome de cada pedido, e rode este comando de novo.")
    return 1
