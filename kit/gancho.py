"""Passo 6: o teste dos 3 segundos. Quem nunca viu o projeto entende do que se trata?"""
from pathlib import Path

from .comum import extrai_json, gravar, motores_prontos, perguntar, precisa, rodar
from .quadros import folha

LEITOR = """Estas são imagens dos 3 primeiros segundos de um vídeo curto, em ordem, da esquerda para a direita.
Você não sabe nada sobre ele. Escreva em português simples, sem adivinhar além do que se vê:
1. Do que é este vídeo? (uma frase)
2. O que eu ganho se continuar vendo? (uma frase)
3. Alguma coisa confunde? (uma frase, ou "nada")"""

JUIZ = """Compare a leitura de uma pessoa com o assunto verdadeiro do vídeo.
ASSUNTO VERDADEIRO: {assunto}
LEITURA DE QUEM SÓ VIU 3 SEGUNDOS: {leitura}
A pessoa entendeu o assunto? Se ela só acertou o tema geral e errou o que o vídeo quer dizer, a resposta é false.
Responda só com JSON: {{"entendeu": true ou false, "o_que_faltou": "uma frase"}}"""


def preparar(video, pasta):
    precisa("ffmpeg")
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    rodar(["ffmpeg", "-v", "error", "-y", "-i", video, "-t", "3", "-c:v", "libx264", "-c:a", "aac", p / "gancho.mp4"])
    folha(video, [0.1, 1.0, 1.9, 2.8], p / "gancho.jpg", colunas=4, largura=400)
    (p / "pergunta.txt").write_text(LEITOR + "\n", encoding="utf-8")
    print(f"pronto: {p}/gancho.mp4, gancho.jpg e pergunta.txt (para testar à mão: abra uma conversa NOVA e cole a pergunta com a imagem)")
    return p / "gancho.jpg"


def testar(video, pasta, assunto, leitor=None, juiz=None):
    leitor = leitor or motores_prontos()[0]
    img = preparar(video, pasta)
    try:
        leitura = perguntar(leitor, LEITOR, [img])
        v = extrai_json(perguntar(juiz or leitor, JUIZ.format(assunto=assunto, leitura=leitura)))
    except (RuntimeError, ValueError) as e:
        print("NÃO TESTADO:", e)
        return 2
    ok = v.get("entendeu") is True
    gravar(Path(pasta) / "gancho.json", {"video": Path(video).name, "leitor": leitor, "assunto": assunto, "leitura": leitura, "entendeu": ok, "o_que_faltou": v.get("o_que_faltou", "")})
    print("\nQuem viu só 3 segundos disse:\n" + leitura)
    print("\nAPROVADO: entendeu do que se trata" if ok else f"\nREPROVADO: {v.get('o_que_faltou')}")
    return 0 if ok else 1
