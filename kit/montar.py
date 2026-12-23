"""Passo 6: monta o vídeo vertical a partir do plano e dos seus arquivos. Só ffmpeg."""
import tempfile
from pathlib import Path

from .comum import ler, precisa, rodar, VIDEOS

W, H, FPS = 1080, 1920, 30
FOTOS = {".jpg", ".jpeg", ".png", ".webp"}
SONS = (".wav", ".mp3", ".m4a", ".ogg")


ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Manchete,{fonte},{tam},{cor},&H00000000,-1,1,7,0,8,60,60,190
Style: Legenda,{fonte},76,&H00FFFFFF,&H00000000,-1,1,5,0,2,90,90,230

[Events]
Format: Layer, Start, End, Style, Text
Dialogue: 0,0:00:00.00,9:00:00.00,Manchete,{manchete}
Dialogue: 0,0:00:00.00,9:00:00.00,Legenda,{fala}
"""


def fonte():
    """Nome de uma fonte grossa do sistema (Linux, Mac ou Windows)."""
    pastas = [Path.home() / ".local/share/fonts", Path.home() / ".fonts", Path("/usr/share/fonts"), Path("/Library/Fonts"),
              Path("/System/Library/Fonts"), Path("C:/Windows/Fonts")]
    for arquivo, nome in (("Montserrat-Black.ttf", "Montserrat Black"), ("Arial Black.ttf", "Arial Black"), ("ariblk.ttf", "Arial Black"),
                          ("Impact.ttf", "Impact"), ("impact.ttf", "Impact")):
        if any(d.is_dir() and next(d.rglob(arquivo), None) for d in pastas):
            return nome
    return "DejaVu Sans"


def segundos_da_fala(fala):
    return max(1.5, len(fala.split()) / 2.6)


def _limpo(t):
    return " ".join(t.split()).replace("\\", "/").replace("{", "(").replace("}", ")")


def _seg(f):
    return float(rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).split()[0])


def conferir(cenas, pasta):
    erros = []
    for c in cenas:
        a = c.get("arquivo")
        if not a:
            erros.append(f"cena {c.get('n')}: falta 'arquivo' (foto ou vídeo): {c.get('como_fazer') or c.get('imagem')}")
        elif not (pasta / a).is_file():
            erros.append(f"cena {c.get('n')}: não achei {pasta / a}")
        elif Path(a).suffix.lower() not in FOTOS | VIDEOS:
            erros.append(f"cena {c.get('n')}: {a} não é foto nem vídeo")
    return erros


def montar(plano, saida, vozes=None, tipo=None):
    """Cada cena do plano pode ter: arquivo (obrigatório), texto (manchete da tela) e inicio (segundo do vídeo bruto).
    A voz é <vozes>/1.wav, 2.wav… Sem voz, o tempo de cada cena sai do tamanho da frase e o vídeo fica mudo."""
    precisa("ffmpeg", "ffprobe")
    cenas, pasta = ler(plano).get("cenas", []), Path(plano).resolve().parent
    erros = conferir(cenas, pasta) if cenas else ["o plano não tem cenas"]
    falas = [next((f for s in SONS if (f := Path(vozes).resolve() / f"{c['n']}{s}").is_file()), None) if vozes else None for c in cenas]
    if vozes:
        erros += [f"cena {c['n']}: não achei a voz {Path(vozes) / str(c['n'])}.wav" for c, f in zip(cenas, falas) if not f]
    if erros:
        print("  ERRO ", "\n  ERRO  ".join(erros))
        print("NÃO MONTEI: faltam arquivos")
        return 1
    tipo, tempos = tipo or fonte(), []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        for k, (c, voz) in enumerate(zip(cenas, falas)):
            dur = _seg(voz) + .25 if voz else segundos_da_fala(c["fala"])
            tempos.append(dur)
            arq, n = (pasta / c["arquivo"]).resolve(), round(dur * FPS)
            if arq.suffix.lower() in FOTOS:   # aproximação lenta, a partir de uma imagem maior para não tremer
                ent = ["-i", arq]
                base = f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},zoompan=z='1+0.10*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS}"
            else:
                ent = ["-stream_loop", "-1", "-ss", str(c.get("inicio", 0)), "-i", arq]
                base = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
            manchete = _limpo(c.get("texto") or "").upper()
            # legenda pelo libass: o drawtext de algumas versões do ffmpeg perde letras quando há acento
            (tmp / f"{k}.ass").write_text(ASS.format(w=W, h=H, fonte=tipo, tam=200 if len(manchete) <= 24 else 150, cor="&H0015CCFA" if k == 0 else "&H00FFFFFF",
                                                     manchete=manchete, fala=_limpo(c.get("fala") or "")), encoding="utf-8")
            filtros = [base, "setsar=1", f"ass={k}.ass"]
            som = ["-i", voz] if voz else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono"]
            rodar(["ffmpeg", "-v", "error", "-y", *ent, *som, "-map", "0:v", "-map", "1:a", "-vf", ",".join(filtros), "-af", "apad", "-t", f"{n / FPS:.3f}", "-r", FPS,
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "1", tmp / f"c{k:03d}.mp4"], pasta=tmp)
        (tmp / "lista.txt").write_text("".join(f"file 'c{k:03d}.mp4'\n" for k in range(len(cenas))))
        Path(saida).parent.mkdir(parents=True, exist_ok=True)
        rodar(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "lista.txt", "-c:v", "copy",
               *(["-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-c:a", "aac", "-ar", "48000"] if vozes else ["-an"]), "-movflags", "+faststart", saida])
    print(f"{saida}: {sum(tempos):.1f} s, {len(cenas)} cenas" + ("" if vozes else " (sem voz: grave e rode de novo com --vozes)"))
    return 0
