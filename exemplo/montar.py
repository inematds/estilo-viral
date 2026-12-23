"""Monta o vídeo da demonstração (1080x1920) em código: imagem com aproximação lenta, letras grandes, voz e legenda.
Uso: python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4   (precisa de Pillow e ffmpeg)

É o motor DESTE exemplo. No seu projeto, a IA monta com a ferramenta que você já usa; o que não muda são as regras e o plano."""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
AMARELO, BRANCO, PRETO, CINZA = "#FACC15", "#FFFFFF", "#0c0c10", "#5b5b68"
FONTE = next((str(f) for n in ("Montserrat-Black.ttf", "Montserrat-ExtraBold.ttf", "Montserrat[wght].ttf", "DejaVuSans-Bold.ttf")
              for d in (Path.home() / ".local/share/fonts", Path.home() / ".fonts", Path("/usr/share/fonts")) if d.exists() for f in d.rglob(n)), None)
IMGS, VOZES, SAIDA = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ROTEIRO = [x.strip() for x in (Path(__file__).parent / "roteiro.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
_f = {}


def fonte(t):
    if t not in _f:
        _f[t] = ImageFont.truetype(FONTE, t)
        try:
            _f[t].set_variation_by_axes([900])
        except OSError:
            pass
    return _f[t]


def linhas(d, y, itens, cx=W // 2):
    """itens: (texto, tamanho, cor); reduz a letra se passar da margem de 70 px."""
    for texto, tam, cor in itens:
        while d.textlength(texto, font=fonte(tam)) > (W - 140 if cx == W // 2 else 400):
            tam -= 4
        d.text((cx, y), texto, font=fonte(tam), fill=cor, anchor="ma", stroke_width=6, stroke_fill="#000000")
        y += int(tam * 1.12)
    return y


def cartao_da_lupa():
    """O quadro que a lupa examina: a manchete que abriu o vídeo."""
    c = Image.new("RGBA", (690, 400), PRETO)
    d = ImageDraw.Draw(c)
    d.rectangle((0, 0, 689, 399), outline=BRANCO, width=6)
    linhas(d, 50, [("COPIOU", 120, BRANCO), ("A EDIÇÃO?", 110, AMARELO)], cx=345)
    return c.rotate(17, expand=True, resample=Image.BICUBIC)


def suave(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 3


def fundo(nome):
    im = Image.open(IMGS / f"{nome}.jpg").convert("RGB")
    e = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * e) + 1, int(im.height * e) + 1), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    return im


def zoom(im, k):
    """Aproximação lenta, 1,00 a 1,10, com posição fracionária para não tremer."""
    z = 1 + .10 * k
    return im.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), Image.BICUBIC)


def edicao(d, caixa, passo):
    """A "edição copiada": a mesma sequência de quadros nas duas telas."""
    x0, y0, x1, y1 = caixa
    cor = ("#155e6b", "#7a2450", "#0f5c44", "#6b5a12")[passo % 4]   # tons escuros: não competem com a manchete
    d.rounded_rectangle(caixa, 34, fill=cor)
    m, cx = (y0 + y1) // 2 - 60, (x0 + x1) // 2
    if passo % 2:
        d.rounded_rectangle((x0 + 40, m - 130, x1 - 40, m + 60), 20, fill=PRETO)
        d.rounded_rectangle((x0 + 70, m + 90, x1 - 70, m + 125), 12, fill=PRETO)
    else:
        d.ellipse((cx - 85, m - 140, cx + 85, m + 30), fill=PRETO)
        d.rounded_rectangle((x0 + 40, m + 60, x1 - 40, m + 160), 40, fill=PRETO)


def cena(n, t, dur, base):
    k = t / dur
    if n == 1:   # as duas telas mostram a mesma edição; em 1,3 s a segunda apaga com o zero
        base = base.copy()
        b, passo = ImageDraw.Draw(base), int(t / .7)
        edicao(b, (186, 1062, 512, 1742), passo)
        edicao(b, (582, 1062, 908, 1742), passo)
        for cx, rot, n_views, cor in ((349, "ORIGINAL", "BOMBOU", "#34d399"), (745, "SUA CÓPIA", "0", "#f87171")):
            b.rounded_rectangle((cx - 163, 1062, cx + 163, 1136), 20, fill=PRETO)
            b.text((cx, 1099), rot, font=fonte(48), fill=BRANCO, anchor="mm")
            if t > 1.3:   # a novidade antes da primeira troca
                b.rounded_rectangle((cx - 163, 1470, cx + 163, 1640), 20, fill=PRETO)
                b.text((cx, 1535), n_views, font=fonte(56 if len(n_views) > 1 else 130), fill=cor, anchor="mm")
                if n_views == "0":
                    b.text((cx, 1613), "visualizações", font=fonte(36), fill=BRANCO, anchor="mm")
    im = zoom(base, k) if base else Image.new("RGB", (W, H), PRETO)
    d = ImageDraw.Draw(im)
    if n == 1:
        linhas(d, 170, [("COPIOU", 200, BRANCO), ("A EDIÇÃO", 190, BRANCO), ("E NÃO", 200, AMARELO), ("FUNCIONOU?", 170, AMARELO)])
    elif n == 2:
        linhas(d, 230, [("0", 620, AMARELO)])
        linhas(d, 900, [("VISUALIZAÇÕES", 110, BRANCO)])
    elif n == 3:
        linhas(d, 130, [("20", int(560 * (.85 + .15 * suave(t / .3))), AMARELO)])
        linhas(d, 790, [("VÍDEOS NOSSOS", 120, BRANCO)])
        for i in range(20):   # apoio: dez que bombaram e dez que não
            x, y, bom = 100 + i % 10 * 89, 1080 + i // 10 * 150, i < 10
            d.rounded_rectangle((x, y, x + 75, y + 125), 12, fill=AMARELO if bom else "#2a2a33", outline=BRANCO if bom else CINZA, width=3)
    elif n == 4:   # um número gigante por vez, e a conclusão escrita
        q = 0 if t < 1.05 else 1 if t < 2.1 else 2
        z = .85 + .15 * suave((t - (0, 1.05, 2.1)[q]) / .3)
        if q < 2:
            rot, num, cor = (("QUEM BOMBOU", "9,7", AMARELO), ("QUEM NÃO BOMBOU", "12,9", "#c4c4d0"))[q]
            linhas(d, 330, [(rot, 104, cor)])
            linhas(d, 560, [(num, int(560 * z), cor)])
            linhas(d, 1250, [("CORTES POR MINUTO", 92, BRANCO)])
        else:
            linhas(d, 430, [("QUEM BOMBOU", 140, BRANCO), ("NÃO CORTOU", 150, BRANCO), ("MAIS", int(330 * z), AMARELO)])
            for y, n_cortes, cor in ((1290, 10, AMARELO), (1450, 13, "#c4c4d0")):   # um minuto de cada grupo, com os cortes marcados
                d.rounded_rectangle((90, y, 990, y + 110), 16, fill="#1d1d27")
                for c in range(1, n_cortes + 1):
                    x = 90 + 900 * c / (n_cortes + 1)
                    if x < 90 + 900 * suave((t - 2.1) / .8):
                        d.rectangle((x - 5, y, x + 5, y + 110), fill=cor)
    elif n == 5:
        if t < 1.2:
            linhas(d, 230, [("PORÉM…", 220, BRANCO)])
            im.paste(LUPA, (525 - LUPA.width // 2, 1135 - LUPA.height // 2), LUPA)
        else:   # exemplo concreto: a tela que a pessoa acabou de ver e o motivo dela
            im = Image.new("RGB", (W, H), PRETO)
            d = ImageDraw.Draw(im)
            if t < 2.6:
                linhas(d, 170, [("NÚMERO", 200, BRANCO), ("GIGANTE", 200, BRANCO)])
                m = int(30 * suave((t - 1.2) / 1.4))
                d.rounded_rectangle((200 - m, 720 - m, 880 + m, 1500 + m), 40, fill="#16161e", outline=BRANCO, width=8)
                linhas(d, 890 - m, [("9,7", 400 + m, AMARELO)])
            else:
                linhas(d, 130, [("O MOTIVO:", 150, AMARELO), ("VOCÊ LÊ EM", 140, BRANCO), ("1 SEGUNDO", 160, BRANCO)])
                if t > 3.0:   # a mesma informação, difícil e fácil de ler
                    for x, borda in ((70, "#f87171"), (560, "#34d399")):
                        d.rounded_rectangle((x, 740, x + 450, 1500), 36, fill="#16161e", outline=borda, width=9)
                    for k, larg in enumerate((370, 330, 360, 290, 350, 310, 370, 260, 340, 300, 360, 220)):
                        d.rounded_rectangle((110, 790 + k * 42, 110 + larg, 806 + k * 42), 8, fill="#6b6b78")
                    linhas(d, 890, [("9,7", 220, AMARELO)], cx=785)
                    linhas(d, 1360, [("DIFÍCIL", 72, "#f87171")], cx=295)
                    linhas(d, 1360, [("FÁCIL", 72, "#34d399")], cx=785)
    else:
        linhas(d, 200, [("VOCÊ", 220, BRANCO), ("COPIAVA…", 200, BRANCO)])
        for q, y, txt, cor, letra in ((.35, 760, "A EDIÇÃO?", "#2a2a33", BRANCO), (.95, 1180, "O MOTIVO?", AMARELO, PRETO)):
            a = suave((t - q) / .3)
            if a > 0:
                d.rounded_rectangle((90, y + (1 - a) * 80, 990, y + 330 + (1 - a) * 80), 50, fill=cor, outline=BRANCO, width=8)
                d.text((540, y + 165 + (1 - a) * 80), txt, font=fonte(int(135 + 6 * k)), fill=letra, anchor="mm")
    return im


def legenda(im, fala, k):
    """Três palavras por vez; a que está sendo dita fica amarela."""
    ps = fala.split()
    pesos = [len(p) + 2 for p in ps]
    alvo, soma, i = k * sum(pesos), 0, 0
    for i, p in enumerate(pesos):
        soma += p
        if soma >= alvo:
            break
    ini = i // 3 * 3
    grupo = [p.upper() for p in ps[ini:ini + 3]]
    d, f = ImageDraw.Draw(im), fonte(66)
    larg = [d.textlength(p, font=f) for p in grupo]
    x = (W - sum(larg) - 22 * (len(grupo) - 1)) / 2
    for j, p in enumerate(grupo):
        d.text((x, 1715), p, font=f, fill=AMARELO if ini + j == i else BRANCO, stroke_width=7, stroke_fill="#000000")
        x += larg[j] + 22


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)


LUPA = cartao_da_lupa()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        partes, durs, falas = [], [], []
        for n in range(1, len(ROTEIRO) + 1):
            v = VOZES / f"{n}.wav"
            f = Path(tmp) / f"{n}.wav"   # sem silêncio nas pontas; respiro curto no fim
            folga = {3: .35, 4: 1.35, 5: .35, 6: .15}.get(n, .22)   # telas com mais leitura ficam um pouco mais
            corta = "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-af", f"{corta},areverse,{corta},areverse,atempo=1.08,apad=pad_dur={folga}", "-ar", "48000", "-ac", "1", str(f)], check=True)
            partes.append(f)
            falas.append(dur(f) - folga)
            durs.append(dur(f))
        lista = Path(tmp) / "l.txt"
        lista.write_text("".join(f"file '{p}'\n" for p in partes))
        som = Path(tmp) / "voz.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
                        "-ar", "48000", str(som)], check=True)
        SAIDA.parent.mkdir(parents=True, exist_ok=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(som),
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(SAIDA)], stdin=subprocess.PIPE)
        bases = {n: fundo(n) for n in (1, 2, 5)}
        ant = None
        for n, dd in enumerate(durs, 1):
            total = round(dd * FPS)
            for q in range(total):
                t = q / FPS
                im = cena(n, t, dd, bases.get(n))
                if n in (2, 5) and ant is not None and q < 6:   # dissolvência curta
                    im = Image.blend(ant, im, (q + 1) / 7)
                limpo = im.copy() if q == total - 1 else None
                legenda(im, ROTEIRO[n - 1], min(1, t / falas[n - 1]))
                p.stdin.write(im.tobytes())
            ant = limpo
        p.stdin.close()
        if p.wait():
            sys.exit("o ffmpeg falhou")
    print(f"{SAIDA}: {sum(durs):.1f} s, cenas {[round(x, 1) for x in durs]}")


if __name__ == "__main__":
    main()
