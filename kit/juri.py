"""Passo 6: três revisores, cada um olhando uma coisa. Só passa quando os três aprovam."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .comum import extrai_json, gravar, ler, motores_prontos, perguntar, voto_isento
from .medir import medir
from .quadros import folha, tempos_do_video
from .regras import aplicar

TETO = 4
FORMATO = ('\nAprove só se você publicaria assim. Aponte no máximo 3 defeitos, do pior para o menor, cada um com o segundo do vídeo e o conserto.'
           '\nVocê só vê quadros parados: não julgue o som nem o movimento.'
           '\nEm "conhecia", diga se você já tinha visto este vídeo antes desta conversa. O que está escrito neste pedido não conta.'
           '\nResponda só com JSON: {"aprova": true ou false, "conhecia": true ou false, "nota": 0 a 10, "defeitos": [{"tempo_s": 0, "defeito": "...", "conserto": "..."}]')
EXTRA = {   # o que só aquele papel responde; fecha o JSON
    "clareza": ', "do_que_e": "uma frase, a frio", "so_imagens": true ou false}\nEm "so_imagens": cobrindo todas as letras, as imagens sozinhas ainda contam a história? '
               'É uma informação para o dono; sozinha, não reprova.',
    "ritmo": "}",
    "estilo": ', "regras": {"R1": "passa", "falha" ou "não conferido"}}\nEm "regras", responda uma por uma, com o id de cada uma. O que não dá para ver nos quadros é "não conferido".',
}
PAPEIS = {
    "clareza": "Você é uma pessoa comum passando o dedo no celular. Não conhece o projeto. A folha mostra o vídeo em ordem ({tempos}).\n"
               "Primeiro diga, a frio, do que ele trata. Só depois julgue.\n"
               "Dá para entender a mensagem só olhando, sem som? As letras se leem no celular? Alguma imagem está sobrando ou confusa?",
    "ritmo": "Você é editor de vídeo curto e julga só o RITMO. A folha mostra o vídeo em ordem ({tempos}).\nMedidas do vídeo: {medidas}\n"
             "Conferência das regras medidas: {aplicadas}\nA troca de imagens segura a atenção, ou cansa, ou arrasta? Alguma imagem fica tempo demais ou some antes de ser lida?",
    "estilo": "Você guarda as regras de um estilo de edição. A folha mostra o vídeo em ordem ({tempos}).\nREGRAS (com o porquê): {regras}\n"
              "O vídeo cumpre o PORQUÊ de cada regra, e não só a aparência? Ele copia marca, rosto ou frase de outra pessoa? (isso reprova)",
}


def veredito(votos):
    """Os três têm de responder e aprovar. Revisor que falhou não conta como sim."""
    return len(votos) == len(PAPEIS) and all(v.get("aprova") is True and not v.get("falhou") for v in votos.values())


def defeito_completo(d):
    if not isinstance(d, dict):
        return False
    t = d.get("tempo_s")
    return (isinstance(t, (int, float)) and not isinstance(t, bool) and t >= 0
            and all(isinstance(d.get(k), str) and d[k].strip() for k in ("defeito", "conserto")))


def completo(papel, v):
    """Voto pela metade não é voto: diz o que faltou, ou None."""
    nota, defeitos = v.get("nota"), v.get("defeitos")
    if not isinstance(v.get("aprova"), bool):
        return "não disse se aprova"
    if isinstance(nota, bool) or not isinstance(nota, (int, float)) or not 0 <= nota <= 10:
        return "não deu nota de 0 a 10"
    if not isinstance(defeitos, list) or not all(defeito_completo(d) for d in defeitos):
        return "não listou os defeitos no formato pedido (segundo, defeito e conserto)"
    if papel == "clareza" and not (isinstance(v.get("do_que_e"), str) and v["do_que_e"].strip() and isinstance(v.get("so_imagens"), bool)):
        return "não disse do que é o vídeo, ou se as imagens bastam"
    return None


def ler_voto(papel, motor, v, ids):
    """Do JSON do revisor ao voto. Quem já conhecia o trabalho não vota; regra que falhou não combina com sim."""
    voto = {"motor": motor, "aprova": v.get("aprova") is True, "nota": v.get("nota"), "defeitos": [d for d in v.get("defeitos") or [] if isinstance(d, dict)] if isinstance(v.get("defeitos"), list) else []}
    if papel == "clareza":
        voto.update({k: v[k] for k in ("do_que_e", "so_imagens") if k in v})
    if papel == "estilo":
        ditas = v.get("regras") if isinstance(v.get("regras"), dict) else {}
        repetida = len({str(k).strip().upper() for k in ditas}) != len(ditas)
        ditas = {str(k).strip().upper(): str(x).strip().lower() for k, x in ditas.items()}
        voto["regras"] = {i: ditas[i.upper()] if ditas.get(i.upper()) in ("passa", "falha") else "não conferido" for i in ids}
        if repetida or any(ditas.get(i.upper()) not in ("passa", "falha", "não conferido", "nao conferido") for i in ids) or not {"passa", "falha"} & set(voto["regras"].values()):
            voto.update(aprova=False, falhou="não respondeu regra por regra; o voto não conta")
        if "falha" in voto["regras"].values():
            voto["aprova"] = False
    try:
        if falta := completo(papel, v):
            raise ValueError(falta)
        voto_isento(v)
    except ValueError as e:
        voto.update(aprova=False, falhou=str(e))
    return voto


def repetidos(antes, agora):
    """O que falhou nesta rodada e na anterior: sinal de método errado, não de acabamento."""
    avisos = []
    for papel, v in agora.items():
        a = antes.get(papel, {})
        if v["aprova"] or a.get("aprova") or v.get("falhou") or a.get("falhou") or not a:
            continue
        iguais = [i for i, x in v.get("regras", {}).items() if x == "falha" and a.get("regras", {}).get(i) == "falha"]
        avisos.append(f"{papel} disse não de novo" + (f" ({', '.join(iguais)} falhou nas duas)" if iguais else ""))
    return avisos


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
            v = extrai_json(perguntar(motor, PAPEIS[papel].format(**dados) + FORMATO + EXTRA[papel], [img]))
            return papel, ler_voto(papel, motor, v, [r["id"] for r in regras["regras"]])
        except (RuntimeError, ValueError) as e:
            return papel, {"motor": motor, "aprova": False, "falhou": str(e)[:300], "defeitos": []}

    with ThreadPoolExecutor(3) as ex:
        votos = dict(ex.map(um, zip(PAPEIS, motores)))
    ok = veredito(votos)
    gravar(p / f"rodada-{n}.json", {"rodada": n, "video": Path(video).name, "aprovado": ok, "nao_conferido": ["som", "movimento"], "votos": votos})
    print(f"Rodada {n} de {TETO}")
    for papel, v in votos.items():
        print(f"  {'SIM' if v['aprova'] else 'NÃO'} {papel} ({v['motor']}) nota {v.get('nota')}" + (f" — não vale: {v['falhou']}" if v.get("falhou") else ""))
        for d in [] if v.get("falhou") else v["defeitos"]:
            print(f"      {d.get('tempo_s')}s: {d.get('defeito')} → {d.get('conserto')}")
    if votos["clareza"].get("so_imagens") is False:
        print("  Sem as letras, as imagens não contam a história sozinhas. Não reprova, mas vale pensar em outra imagem.")
    soltas = [i for i, x in votos["estilo"].get("regras", {}).items() if x == "não conferido"]
    if soltas:
        print(f"  Regras não conferidas pelo revisor de estilo: {', '.join(soltas)}. Olhe você.")
    print("  Som e movimento: NÃO CONFERIDOS (os revisores só veem quadros). Assista com o som ligado.")
    if n > 1 and (de_novo := repetidos(ler(p / f"rodada-{n - 1}.json").get("votos", {}), votos)):
        print(f"  {'; '.join(de_novo)}. Se é o mesmo defeito, mude o jeito de fazer, não o acabamento.")
    if ok:
        print("APROVADO pelos três. Falta o seu sim.")
        return 0
    if any(v.get("falhou") for v in votos.values()):
        print("INCOMPLETO: um voto não valeu (sem resposta completa, ou de quem já conhecia o trabalho); isso não vale como aprovação.")
        return 2
    print("REPROVADO: conserte os defeitos e rode de novo.")
    return 1
