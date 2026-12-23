"""Passo 5: o teste dos 3 segundos. Quem nunca viu o projeto entende do que se trata?"""
from pathlib import Path

from .comum import extrai_json, gravar, motores_prontos, perguntar, precisa, rodar
from .medir import duracao_da_imagem
from .quadros import folha

LEITOR = """Estas são imagens dos 3 primeiros segundos de um vídeo curto, em ordem, da esquerda para a direita.
Você não sabe nada sobre ele. Escreva em português simples, sem adivinhar além do que se vê:
1. Do que é este vídeo? (uma frase)
2. O que eu ganho se continuar vendo? (uma frase)
3. Alguma coisa confunde? (uma frase, ou "nada")"""

LEITOR_IMAGEM = LEITOR.replace("Estas são imagens dos 3 primeiros segundos de um vídeo curto, em ordem, da esquerda para a direita.",
                               "Esta é a primeira imagem de um vídeo curto.")
FOTOS = {".jpg", ".jpeg", ".png", ".webp"}

JUIZ = """Compare a leitura de uma pessoa com o assunto verdadeiro do vídeo.
ASSUNTO VERDADEIRO: {assunto}
LEITURA DE QUEM SÓ VIU O COMEÇO: {leitura}
A pessoa entendeu o assunto? Se ela só acertou o tema geral e errou o que o vídeo quer dizer, a resposta é false.
Responda só com JSON: {{"entendeu": true ou false, "o_que_faltou": "uma frase"}}"""


def pergunta(video):
    return LEITOR_IMAGEM if Path(video).suffix.lower() in FOTOS else LEITOR


def preparar(video, pasta):
    """Aceita o vídeo ou, antes dele, só uma imagem parada da abertura: sai mais barato mudar a ideia ali."""
    precisa("ffmpeg")
    if not Path(video).is_file():
        raise SystemExit(f"não achei {video}")
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    (p / "pergunta.txt").write_text(pergunta(video) + "\n", encoding="utf-8")
    if Path(video).suffix.lower() in FOTOS:
        rodar(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1", "-q:v", "3", p / "gancho.jpg"])
        print(f"pronto: {p}/gancho.jpg e pergunta.txt (para testar à mão: abra uma conversa NOVA e cole a pergunta com a imagem)")
        return p / "gancho.jpg"
    dur = duracao_da_imagem(video)
    if dur < 2.995:   # folga só para o arredondamento do próprio arquivo
        raise SystemExit(f"NÃO TESTADO: a abertura tem {dur:.2f} s. Monte com as primeiras cenas do plano, até completar 3 segundos")
    rodar(["ffmpeg", "-v", "error", "-y", "-i", video, "-t", "3", "-c:v", "libx264", "-c:a", "aac", p / "gancho.mp4"])
    folha(video, [0.1, 1.0, 1.9, 2.8], p / "gancho.jpg", colunas=4, largura=400, todos=True)
    print(f"pronto: {p}/gancho.mp4, gancho.jpg e pergunta.txt (para testar à mão: abra uma conversa NOVA e cole a pergunta com a imagem)")
    return p / "gancho.jpg"


def testar(video, pasta, assunto, leitor=None, juiz=None):
    leitor = leitor or motores_prontos()[0]
    img = preparar(video, pasta)
    try:
        leitura = perguntar(leitor, pergunta(video), [img])
        v = extrai_json(perguntar(juiz or leitor, JUIZ.format(assunto=assunto, leitura=leitura)))
        if not isinstance(v.get("entendeu"), bool):
            raise ValueError("o juiz não disse se a pessoa entendeu")
    except (RuntimeError, ValueError) as e:
        print("NÃO TESTADO:", e)
        return 2
    ok = v["entendeu"]
    gravar(Path(pasta) / "gancho.json", {"video": Path(video).name, "leitor": leitor, "assunto": assunto, "leitura": leitura, "entendeu": ok, "o_que_faltou": v.get("o_que_faltou", "")})
    print("\nQuem viu só o começo disse:\n" + leitura)
    print("\nAPROVADO: entendeu do que se trata" if ok else f"\nREPROVADO: {v.get('o_que_faltou')}\nMude a ideia da abertura, não o acabamento.")
    return 0 if ok else 1
