"""Folhas de quadros e a ficha dos porquês (passo 2)."""
import hashlib
import math
import tempfile
from pathlib import Path

from .comum import fim, gravar, ler, precisa, rodar
from .medir import medir

PARTES = ["gancho", "legenda", "imagem de apoio", "gráfico", "transição", "som", "fecho"]
VAZIAS = ("bonito", "chama atenção", "chama a atenção", "fica legal", "moderno", "é viral", "engaja", "impactante",
          "dinâmico", "profissional", "premium", "estiloso", "fica bom", "prende a atenção", "segura a atenção", "dá emoção")
NADA = ("nada", "nothing", "nenhuma", "não perde nada", "não se perde nada")


def folha(video, tempos, saida, colunas=6, largura=300, todos=False):
    """Um quadro por tempo, lado a lado, em ordem. Com `todos`, a falta de um quadro interrompe."""
    precisa("ffmpeg")
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for n, t in enumerate(tempos):
            rodar(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={largura}:-2", f"{tmp}/{n:03d}.png"])
        n = len(list(Path(tmp).glob("*.png")))
        if todos and n != len(tempos):
            raise SystemExit(f"NÃO TESTADO: só consegui tirar {n} de {len(tempos)} quadros de {Path(video).name}. Exporte o vídeo de novo, com 24 quadros por segundo ou mais")
        linhas = -(-n // colunas)
        rodar(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/%03d.png", "-vf", f"tile={min(n, colunas)}x{linhas}:padding=6", "-frames:v", "1", "-q:v", "3", saida])
    return saida


def tempos_do_video(m, maximo=18):
    """3 quadros do gancho + o meio de cada imagem do vídeo, sem buraco: troca sutil também aparece na folha."""
    dur = m["medidas"]["duracao_s"]
    marcos = [0.0] + m["cortes_s"] + [dur]
    meios = [round((a + b) / 2, 2) for a, b in zip(marcos, marcos[1:])]
    if len(meios) < 6:   # poucos cortes: espaça
        meios = [round(dur * (i + .5) / 8, 2) for i in range(8)]
    passo = max(1, -(-len(meios) // (maximo - 3)))
    ts = sorted({t for t in [0.1, 1.0, 2.5] + meios[::passo] if t < dur - .1})
    vao = max(.9, dur / 30)   # revisor que não vê uma tela julga errado
    for x, y in zip(ts[:], ts[1:] + [dur]):
        n = math.ceil((y - x) / vao - 1e-6)
        ts += [round(x + (y - x) * i / n, 2) for i in range(1, n)]
    return sorted(ts)


def marca(video):
    """Identidade pelo conteúdo: dois arquivos com o mesmo nome em pastas diferentes são vídeos diferentes."""
    with open(video, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()[:12] if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()[:12]


def ficha(video, saida_dir):
    m = medir(video)
    ts = tempos_do_video(m)
    base = Path(saida_dir) / Path(video).stem
    destino = Path(f"{base}-porques.json")
    if destino.exists() and (velho := ler(destino).get("id")) != marca(video):
        raise SystemExit(f"{destino} é de outro vídeo com o mesmo nome. Use outra pasta de saída" if velho else
                         f"{destino} é da versão 1.0 e não diz de qual arquivo é. Use outra pasta de saída; se for mesmo deste vídeo, acrescente nela \"id\": \"{marca(video)}\"")
    folha(video, ts, f"{base}-folha.jpg")
    if destino.exists():
        print(f"mantive {destino} (já existe)")
    else:
        gravar(destino, {"video": Path(video).name, "id": marca(video), "itens": [
            {"tempo_s": t, "parte": "gancho" if t <= 3 else "", "momento": "", "o_que_vejo": "", "como_se_move": "", "por_que_esta_ali": "", "o_que_perde_sem": ""} for t in ts]})
    print(f"folha: {base}-folha.jpg\nficha: {destino}")


def enfeite(item):
    """Teste de tirar: se nada se perde sem o quadro, ele é enfeite e não vai para o plano."""
    return (item.get("o_que_perde_sem") or "").lower().strip(" .!") in NADA


def repeticao(arquivos):
    """O mesmo tipo de momento em 2 ou mais vídeos é estilo; em um só, é daquele vídeo."""
    onde, nomes, erros = {}, {}, []
    for a in arquivos:
        d = ler(a)
        nome = d.get("video") or Path(a).stem
        quem = d.get("id")
        if not quem:   # sem id, a ficha antiga e a nova do mesmo vídeo contariam como dois vídeos
            erros.append(f"{a}: ficha da versão 1.0, sem 'id'. Rode `python3 -m kit ficha <video> <pasta nova>`: o id sai na ficha nova; copie para esta")
            continue
        nomes[quem] = nome
        if e := erros_da_ficha(d)[0]:
            erros.append(f"{a}: a ficha ainda não passa em `porques` ({len(e)} erro(s)); termine antes de comparar")
        for i in d.get("itens", []):
            m = " ".join((i.get("momento") or "").lower().split())
            if m and not enfeite(i):
                onde.setdefault(m, set()).add(quem)
    if erros:
        return fim(erros, "")
    if len(nomes) < 2:
        return fim(["traga as fichas de 2 ou mais vídeos: com um só, não dá para separar o estilo do que é daquele vídeo"], "")
    if not onde:
        return fim(["nenhuma ficha tem o campo 'momento' preenchido; dê o mesmo nome ao mesmo tipo de momento em todos os vídeos"], "")
    ordem = sorted(onde.items(), key=lambda x: (-len(x[1]), x[0]))
    estilo = [f"{m} ({len(v)} de {len(nomes)} vídeos)" for m, v in ordem if len(v) > 1]
    so_um = [f"{m} (só em {nomes[next(iter(v))]})" for m, v in ordem if len(v) == 1]
    for titulo, lista in (("É do estilo, pode virar regra:", estilo), ("É daquele vídeo, não vira regra:", so_um)):
        if lista:
            print(titulo, *lista, sep="\n    - ")
    return fim([] if estilo else ["nenhum momento se repete entre os vídeos: ou os nomes estão diferentes, ou eles não são do mesmo estilo"],
               f"{len(estilo)} momento(s) se repetem")


def erros_da_ficha(d):
    """(erros, enfeites) de uma ficha."""
    erros, vistos = [], {}
    itens = d.get("itens", [])
    if not itens:
        erros.append("a ficha não tem itens")
    for i in itens:
        onde = f"{i.get('tempo_s')}s"
        if i.get("parte") not in PARTES:
            erros.append(f"{onde}: 'parte' tem de ser uma destas: {', '.join(PARTES)}")
        if enfeite(i):   # sem função: não precisa de porquê
            if len((i.get("o_que_vejo") or "").split()) < 4:
                erros.append(f"{onde}: 'o_que_vejo' está vazio ou curto demais")
            continue
        # fichas da versão 1.0 não têm 'como_se_move': só é cobrado de quem tem o campo
        for campo in ("o_que_vejo", "por_que_esta_ali", "o_que_perde_sem") + (("como_se_move",) if "como_se_move" in i else ()):
            if len((i.get(campo) or "").split()) < 4:
                erros.append(f"{onde}: '{campo}' está vazio ou curto demais")
        pq = (i.get("por_que_esta_ali") or "").lower().strip()
        if len(pq.split()) < 9 and any(v in pq for v in VAZIAS):
            erros.append(f"{onde}: \"{pq}\" serve para qualquer quadro. O que a pessoa entende ou sente ali que não sentiria sem ele?")
        if pq and pq in vistos:
            erros.append(f"{onde}: o porquê é igual ao de {vistos[pq]}")
        vistos.setdefault(pq, onde)
    enfeites = [f"{i.get('tempo_s')}s: {i.get('o_que_vejo')}" for i in itens if enfeite(i)]
    if itens and len(enfeites) == len(itens):
        erros.append("todos os quadros saíram como enfeite; olhe de novo o que cada um faz por quem assiste")
    return erros, enfeites


def conferir(arquivo):
    d = ler(arquivo)
    itens, (erros, enfeites) = d.get("itens", []), erros_da_ficha(d)
    if enfeites:
        print("  Enfeite (sem ele nada se perde): não leve para o plano.", *enfeites, sep="\n    - ")
    return fim(erros, f"{len(itens) - len(enfeites)} quadros com porquê")
