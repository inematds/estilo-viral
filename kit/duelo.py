"""Extra: duelo cego. O seu vídeo e a referência, sem nome, lado a lado. Não entra na conta dos três revisores."""
import random
from pathlib import Path

from .comum import extrai_json, gravar, motores_prontos, perguntar, voto_isento
from .medir import medir
from .quadros import folha, tempos_do_video

PEDIDO = """São duas folhas de quadros, cada uma de um vídeo curto, em ordem. A primeira imagem é o vídeo A; a segunda é o vídeo B.
Segundos dos quadros de A: {ta}
Segundos dos quadros de B: {tb}
Os assuntos podem ser diferentes: compare só a edição, por estes critérios:
- a abertura diz do que é o vídeo, sem som;
- cada ideia ganha uma imagem, e ela fica o bastante para ser lida;
- letras e números se leem em um celular;
- há uma virada que dá motivo para continuar;
- o fim fecha o que a abertura prometeu.
Compare o mesmo momento nos dois: a abertura, a maior virada e o fim. Diga qual é mais bem feito, a maior falha do mais fraco e o conserto.
Você só vê quadros parados: não julgue o som nem o movimento. Em "conhecia", diga se você já tinha visto um dos dois antes desta conversa. O que está escrito neste pedido não conta.
Responda só com JSON: {{"melhor": "A", "B" ou "empate", "conhecia": true ou false, "motivo": "uma frase", "maior_falha": "uma frase, com o segundo", "conserto": "uma frase"}}"""


def rodar_duelo(meu, referencia, pasta, motor=None, sorteio=random.choice):
    p = Path(pasta)   # as regras da pessoa não vão no pedido: o texto delas pode contar de quem é cada vídeo
    motor = motor or motores_prontos()[0]
    n = len(list(p.glob("duelo-*.json"))) + 1
    letra = sorteio(["A", "B"])   # a IA nunca recebe esta chave nem o nome dos arquivos
    ordem = (meu, referencia) if letra == "A" else (referencia, meu)
    tempos = [tempos_do_video(medir(v)) for v in ordem]
    imgs = [folha(v, ts, p / f"duelo-{n}-{nome}.jpg") for v, ts, nome in zip(ordem, tempos, "AB")]
    pedido = PEDIDO.format(ta=", ".join(map(str, tempos[0])), tb=", ".join(map(str, tempos[1])))
    try:
        v = extrai_json(perguntar(motor, pedido, imgs))
        melhor = str(v.get("melhor", "")).strip().upper()
        if melhor not in ("A", "B", "EMPATE"):
            raise ValueError(f"resposta sem vencedor: {v.get('melhor')}")
        voto_isento(v)
    except (RuntimeError, ValueError) as e:
        print("NÃO TESTADO:", e)
        return 2
    resultado = "empate" if melhor == "EMPATE" else "seu" if melhor == letra else "referência"
    gravar(p / f"duelo-{n}.json", {"duelo": n, "motor": motor, "seu_video_era": letra, "melhor": resultado, "nao_conferido": ["som", "movimento"],
                                   **{k: v.get(k, "") for k in ("motivo", "maior_falha", "conserto")}})
    print(f"Duelo {n} ({motor}): o seu vídeo era o {letra}. Motivo: {v.get('motivo')}")
    print(f"  Maior falha do mais fraco: {v.get('maior_falha')} → {v.get('conserto')}")
    print("  Som e movimento: NÃO CONFERIDOS. Assista aos dois com o som ligado.")
    print({"seu": "GANHOU: a edição do seu foi escolhida às cegas", "empate": "EMPATE: não vale como vitória",
           "referência": "PERDEU: a referência foi escolhida; comece pela maior falha"}[resultado])
    return 0 if resultado == "seu" else 1
