"""Passo 1: transforma a edição de um vídeo em números. Só ffmpeg e a biblioteca padrão do Python."""
import json
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean, median

from .comum import gravar, precisa, rodar, videos

L, A, FPS = 32, 56, 10          # miniatura usada para medir (basta para corte, movimento, brilho e cor)
CORTE, PARADO = 22.0, 0.45      # diferença média entre quadros (0 a 255)

# nome -> (explicação, casas decimais). É a lista que o resto do kit conhece.
MEDIDAS = {
    "duracao_s": ("duração (s)", 1),
    "trocas_por_min": ("trocas de imagem por minuto", 1),
    "plano_medio_s": ("tempo médio de cada imagem (s)", 2),
    "trocas_3s": ("trocas nos 3 primeiros segundos", 0),
    "movimento": ("movimento dentro da imagem (0 a 100)", 2),
    "movimento_3s": ("movimento nos 3 primeiros segundos", 2),
    "maior_parado_s": ("maior trecho com a tela parada (s)", 1),
    "brilho": ("brilho médio (0 a 100)", 1),
    "contraste": ("contraste (0 a 100)", 1),
    "cor": ("força da cor (0 a 100)", 1),
    "som_comeca_s": ("quando o som começa (s)", 2),
    "silencio_pct": ("quanto do vídeo é silêncio (%)", 1),
    "volume_lufs": ("volume (LUFS)", 1),
}


def _quadros(video):
    bruto = rodar(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", f"fps={FPS},scale={L}:{A}:flags=area",
                   "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], binario=True)
    n = L * A * 3
    return [bruto[i:i + n] for i in range(0, len(bruto) - n + 1, n)]


def _dif(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def cortes(difs):
    """Corte seco = salto grande e bem acima dos vizinhos (movimento rápido não conta)."""
    achados = []
    for i, d in enumerate(difs):
        viz = difs[max(0, i - 4):i] + difs[i + 1:i + 5]
        if d >= CORTE and d >= 2.5 * (median(viz) if viz else 0) and (not achados or i + 1 - achados[-1] >= 3):
            achados.append(i + 1)
    return achados


def trocas_suaves(qs, secos):
    """Dissolvência e deslize: a imagem de 0,5 s antes é outra 0,5 s depois, sem salto entre quadros vizinhos."""
    j = FPS // 2
    w = [_dif(qs[max(0, i - j)], qs[min(len(qs) - 1, i + j)]) for i in range(len(qs))]
    base = max(10.0, 3 * median(w))
    achados = []
    for i, x in enumerate(w):
        perto = w[max(0, i - 8):i + 9]
        if x >= base and x == max(perto) and all(abs(i - c) > 6 for c in secos + achados):
            achados.append(i)
    return achados


def duracao_da_imagem(video):
    """Do primeiro ao último quadro, sem arredondar e sem contar o som, que pode ser mais longo."""
    linhas = rodar(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,duration_time", "-of", "json", video], binario=True)
    ps = [(float(p["pts_time"]), float(p.get("duration_time") or 0)) for p in json.loads(linhas).get("packets", []) if p.get("pts_time")]
    return max(a + d for a, d in ps) - min(a for a, _ in ps) if ps else 0.0


def _som(video):
    faixas = rodar(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", video])
    if not faixas.strip():
        return None
    txt = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "silencedetect=noise=-38dB:d=0.3,ebur128", "-f", "null", "-"])
    ini = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", txt)]
    ate = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", txt)]
    lufs = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", txt)
    return ini, ate, (float(lufs[-1]) if lufs and lufs[-1] != "-inf" else None)


def medir(video):
    precisa("ffmpeg", "ffprobe")
    video = Path(video)
    qs = _quadros(video)
    if len(qs) < 2:
        raise SystemExit(f"{video.name}: vídeo curto demais ou sem imagem")
    dur = len(qs) / FPS
    difs = [_dif(a, b) for a, b in zip(qs, qs[1:])]
    secos = cortes(difs)
    cs = sorted(secos + trocas_suaves(qs, secos))
    dentro = [d for i, d in enumerate(difs) if i + 1 not in secos]
    maior = atual = 0
    for d in difs:
        atual = atual + 1 if d < PARADO else 0
        maior = max(maior, atual)
    brilho, contraste, cor = [], [], []
    for q in qs[::5]:
        luz = [(r * 299 + g * 587 + b * 114) / 1000 for r, g, b in zip(q[::3], q[1::3], q[2::3])]
        m = mean(luz)
        brilho.append(m)
        contraste.append((sum((x - m) ** 2 for x in luz) / len(luz)) ** .5)
        cor.append(mean(max(p) - min(p) for p in zip(q[::3], q[1::3], q[2::3])))
    pct = 100 / 255
    r = {"duracao_s": dur, "trocas_por_min": len(cs) * 60 / dur, "plano_medio_s": dur / (len(cs) + 1),
         "trocas_3s": sum(c <= 3 * FPS for c in cs), "movimento": mean(dentro or [0]) * pct,
         "movimento_3s": mean([d for i, d in enumerate(difs[:3 * FPS]) if i + 1 not in secos] or [0]) * pct,
         "maior_parado_s": maior / FPS, "brilho": mean(brilho) * pct, "contraste": mean(contraste) * pct, "cor": mean(cor) * pct,
         "som_comeca_s": None, "silencio_pct": None, "volume_lufs": None}
    som = _som(video)
    if som:
        ini, ate, lufs = som
        pares = [(a, b) for a, b in zip(ini, ate + [dur])]
        r["silencio_pct"] = min(100.0, 100 * sum(max(0, b - a) for a, b in pares) / dur)
        r["som_comeca_s"] = pares[0][1] if pares and pares[0][0] < 0.05 else 0.0
        r["volume_lufs"] = lufs
    r = {k: (None if v is None else round(v, MEDIDAS[k][1])) for k, v in r.items()}
    return {"video": video.name, "medidas": r, "cortes_s": [round(c / FPS, 1) for c in cs]}


def medir_pasta(pasta, saida):
    lista = videos(pasta)
    if not lista:
        raise SystemExit(f"nenhum vídeo em {pasta}")
    with ProcessPoolExecutor(min(4, len(lista))) as ex:
        res = list(ex.map(medir, lista))
    for r in res:
        print(f"  medi {r['video']}: {r['medidas']['trocas_por_min']} trocas/min")
    gravar(saida, res)
    return res
