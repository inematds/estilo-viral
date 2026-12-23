"""Passo 7: três revisores, cada um olhando uma coisa. Só passa quando os três aprovam."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .comum import extrai_json, gravar, ler, motores_prontos, perguntar
from .medir import medir
from .quadros import folha, tempos_do_video
from .regras import aplicar

TETO = 4
FORMATO = ('\nAprove só se você publicaria assim. Aponte no máximo 3 defeitos, do pior para o menor, cada um com o segundo do vídeo e o conserto.'
           '\nResponda só com JSON: {"aprova": true ou false, "nota": 0 a 10, "defeitos": [{"tempo_s": 0, "defeito": "...", "conserto": "..."}]}')
PAPEIS = {
    "clareza": "Você é uma pessoa comum passando o dedo no celular. Não conhece o projeto. A folha mostra o vídeo em ordem ({tempos}).\n"
               "Dá para entender a mensagem só olhando, sem som? As letras se leem no celular? Alguma imagem está sobrando ou confusa?",
    "ritmo": "Você é editor de vídeo curto e julga só o RITMO. A folha mostra o vídeo em ordem ({tempos}).\nMedidas do vídeo: {medidas}\n"
             "Conferência das regras medidas: {aplicadas}\nA troca de imagens segura a atenção, ou cansa, ou arrasta? Alguma imagem fica tempo demais ou some antes de ser lida?",
    "estilo": "Você guarda as regras de um estilo de edição. A folha mostra o vídeo em ordem ({tempos}).\nREGRAS (com o porquê): {regras}\n"
              "O vídeo cumpre o PORQUÊ de cada regra, e não só a aparência? Ele copia marca, rosto ou frase de outra pessoa? (isso reprova)",
}


def veredito(votos):
    """Os três têm de responder e aprovar. Revisor que falhou não conta como sim."""
    return len(votos) == len(PAPEIS) and all(v.get("aprova") is True and not v.get("falhou") for v in votos.values())


def rodar_juri(video, regras_arq, pasta, motores=None):
    if not motores:   # duas IAs: mistura; uma só: três conversas separadas nela
        prontos = motores_prontos()
        motores = (prontos[0], prontos[-1], prontos[0])
    p = Path(pasta)
    n = len(list(p.glob("rodada-*.json"))) + 1
    if n > TETO:
        print(f"PARE: já foram {TETO} rodadas sem acordo. Agora quem decide é você: o problema deve estar no plano ou nas regras.")
        return 3
    m, regras = medir(video), ler(regras_arq)
    ts = tempos_do_video(m)
    img = folha(video, ts, p / f"rodada-{n}.jpg")
    dados = {"tempos": "segundos " + ", ".join(map(str, ts)), "medidas": json.dumps(m["medidas"], ensure_ascii=False),
             "aplicadas": "; ".join(f"{i} {'ok' if ok else 'FORA'} {t}" for i, ok, t in aplicar(regras, m["medidas"])),
             "regras": "; ".join(f"{r['id']} {r['regra']} (porque {r['por_que']})" for r in regras["regras"])}

    def um(par):
        papel, motor = par
        try:
            v = extrai_json(perguntar(motor, PAPEIS[papel].format(**dados) + FORMATO, [img]))
            return papel, {"motor": motor, "aprova": v.get("aprova") is True, "nota": v.get("nota"), "defeitos": v.get("defeitos", [])}
        except (RuntimeError, ValueError) as e:
            return papel, {"motor": motor, "aprova": False, "falhou": str(e)[:300], "defeitos": []}

    with ThreadPoolExecutor(3) as ex:
        votos = dict(ex.map(um, zip(PAPEIS, motores)))
    ok = veredito(votos)
    gravar(p / f"rodada-{n}.json", {"rodada": n, "video": Path(video).name, "aprovado": ok, "votos": votos})
    print(f"Rodada {n} de {TETO}")
    for papel, v in votos.items():
        print(f"  {'SIM' if v['aprova'] else 'NÃO'} {papel} ({v['motor']}) nota {v.get('nota')}" + (f" — não respondeu: {v['falhou']}" if v.get("falhou") else ""))
        for d in v["defeitos"]:
            print(f"      {d.get('tempo_s')}s: {d.get('defeito')} → {d.get('conserto')}")
    if ok:
        print("APROVADO pelos três. Falta o seu sim.")
        return 0
    if any(v.get("falhou") for v in votos.values()):
        print("INCOMPLETO: um revisor não respondeu; isso não vale como aprovação.")
        return 2
    print("REPROVADO: conserte os defeitos e rode de novo.")
    return 1
