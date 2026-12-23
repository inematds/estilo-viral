"""Folhas de quadros e a ficha dos porquês (passo 3)."""
import math
import tempfile
from pathlib import Path

from .comum import fim, gravar, ler, precisa, rodar
from .medir import medir

PARTES = ["gancho", "legenda", "imagem de apoio", "gráfico", "transição", "som", "fecho"]
VAZIAS = ("bonito", "chama atenção", "chama a atenção", "fica legal", "moderno", "é viral", "engaja", "impactante")


def folha(video, tempos, saida, colunas=6, largura=300):
    """Um quadro por tempo, lado a lado, em ordem."""
    precisa("ffmpeg")
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for n, t in enumerate(tempos):
            rodar(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={largura}:-2", f"{tmp}/{n:03d}.png"])
        n = len(list(Path(tmp).glob("*.png")))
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


def ficha(video, saida_dir):
    m = medir(video)
    ts = tempos_do_video(m)
    base = Path(saida_dir) / Path(video).stem
    folha(video, ts, f"{base}-folha.jpg")
    destino = Path(f"{base}-porques.json")
    if destino.exists():
        print(f"mantive {destino} (já existe)")
    else:
        gravar(destino, {"video": Path(video).name, "itens": [
            {"tempo_s": t, "parte": "gancho" if t <= 3 else "", "o_que_vejo": "", "por_que_esta_ali": "", "o_que_perde_sem": ""} for t in ts]})
    print(f"folha: {base}-folha.jpg\nficha: {destino}")


def conferir(arquivo):
    d, erros, vistos = ler(arquivo), [], {}
    itens = d.get("itens", [])
    if not itens:
        erros.append("a ficha não tem itens")
    for i in itens:
        onde = f"{i.get('tempo_s')}s"
        if i.get("parte") not in PARTES:
            erros.append(f"{onde}: 'parte' tem de ser uma destas: {', '.join(PARTES)}")
        for campo in ("o_que_vejo", "por_que_esta_ali", "o_que_perde_sem"):
            if len((i.get(campo) or "").split()) < 4:
                erros.append(f"{onde}: '{campo}' está vazio ou curto demais")
        pq = (i.get("por_que_esta_ali") or "").lower().strip()
        if len(pq.split()) < 9 and any(v in pq for v in VAZIAS):
            erros.append(f"{onde}: \"{pq}\" serve para qualquer quadro. O que a pessoa entende ou sente ali que não sentiria sem ele?")
        if pq and pq in vistos:
            erros.append(f"{onde}: o porquê é igual ao de {vistos[pq]}")
        vistos.setdefault(pq, onde)
    return fim(erros, f"{len(itens)} quadros com porquê")
