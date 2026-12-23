"""python3 -m kit <comando>. Veja o README."""
import argparse
import sys

from . import comparar, duelo, gancho, juri, montar, plano, pronto, quadros, regras
from .medir import MEDIDAS, medir


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m kit", description="Aprenda o estilo de edição e o porquê dele, e confira o seu vídeo.")
    s = p.add_subparsers(dest="cmd", required=True)

    def c(nome, ajuda, *args):
        x = s.add_parser(nome, help=ajuda)
        for a in args:
            x.add_argument(a)
        return x

    c("pronto", "confere Python, FFmpeg e se a sua IA responde (faça antes de tudo)")
    c("medidas", "lista as medidas que as regras podem usar")
    c("medir", "mede um vídeo", "video")
    c("comparar", "compara <pasta>/deram-certo com <pasta>/falharam", "pasta")
    c("ficha", "folha de quadros + ficha dos porquês", "video", "saida")
    c("porques", "confere a ficha dos porquês", "arquivo")
    c("repeticao", "o que se repete em 2 ou mais vídeos (estilo) e o que é de um só").add_argument("arquivos", nargs="+")
    c("regras", "confere as regras do estilo", "arquivo")
    c("testar", "mede o vídeo contra as regras", "regras", "video")
    nt = c("nota", "seu comentário reescreve uma regra", "regras", "id", "comentario", "nova")
    nt.add_argument("--min", type=float, help="novo mínimo da medida da regra")
    nt.add_argument("--max", type=float, help="novo máximo da medida da regra")
    nt.add_argument("--reprovado", help="o vídeo que você rejeitou: a regra nova tem de barrar ele")
    nt.add_argument("--olho", help="nova pergunta de conferência, em regra de olho")
    nt.add_argument("--barra", action="store_true", help="em regra de olho: você assistiu ao vídeo rejeitado e a regra nova barra ele")
    c("plano", "roteiro.txt vira plano.json, uma imagem por frase", "roteiro", "saida")
    c("conferir-plano", "confere o plano", "plano").add_argument("--regras")
    c("pedidos", "escreve o pedido de cada cena 'gerar', para colar em qualquer gerador de imagem ou vídeo", "plano")
    m = c("montar", "monta o vídeo vertical com o plano e os seus arquivos", "plano", "saida")
    m.add_argument("--vozes", help="pasta com 1.wav, 2.wav… (uma gravação por frase)")
    m.add_argument("--fonte", help="nome de uma fonte instalada, ex.: Arial Black")
    g = c("gancho", "teste dos 3 segundos (vídeo, ou antes dele só uma imagem parada)", "video", "pasta")
    g.add_argument("--assunto", help="o que o vídeo quer dizer (sem ele, só prepara os arquivos)")
    g.add_argument("--leitor", choices=["codex", "claude"], help="padrão: a IA que estiver instalada")
    j = c("juri", "três revisores até concordarem", "video", "regras", "pasta")
    j.add_argument("--motores", help="quem faz clareza,ritmo,estilo; padrão: as IAs instaladas")
    du = c("duelo", "extra: o seu vídeo contra a referência, às cegas", "meu", "referencia", "pasta")
    du.add_argument("--motor", choices=["codex", "claude"], help="padrão: a IA que estiver instalada")
    a = p.parse_args(argv)

    if a.cmd == "pronto":
        return pronto.conferir()
    if a.cmd == "medidas":
        for k, (nome, _) in MEDIDAS.items():
            print(f"{k:16} {nome}")
        return 0
    if a.cmd == "medir":
        r = medir(a.video)
        for k, v in r["medidas"].items():
            print(f"{MEDIDAS[k][0]:44} {'sem som' if v is None else v}")
        return 0
    if a.cmd == "comparar":
        comparar.executar(a.pasta)
        return 0
    if a.cmd == "ficha":
        quadros.ficha(a.video, a.saida)
        return 0
    if a.cmd == "porques":
        return quadros.conferir(a.arquivo)
    if a.cmd == "repeticao":
        return quadros.repeticao(a.arquivos)
    if a.cmd == "duelo":
        return duelo.rodar_duelo(a.meu, a.referencia, a.pasta, a.motor)
    if a.cmd == "regras":
        return regras.conferir(a.arquivo)
    if a.cmd == "testar":
        return regras.testar(a.regras, a.video)
    if a.cmd == "nota":
        return regras.nota(a.regras, a.id, a.comentario, a.nova, a.min, a.max, a.reprovado, a.olho, a.barra)
    if a.cmd == "plano":
        return plano.criar(a.roteiro, a.saida)
    if a.cmd == "conferir-plano":
        return plano.conferir(a.plano, a.regras)
    if a.cmd == "pedidos":
        return plano.pedidos(a.plano)
    if a.cmd == "montar":
        return montar.montar(a.plano, a.saida, a.vozes, a.fonte)
    if a.cmd == "gancho":
        if a.assunto:
            return gancho.testar(a.video, a.pasta, a.assunto, a.leitor)
        gancho.preparar(a.video, a.pasta)
        return 0
    motores = a.motores.split(",") if a.motores else None
    if motores and len(motores) != 3:
        p.error("--motores precisa de três nomes, ex.: codex,claude,codex")
    return juri.rodar_juri(a.video, a.regras, a.pasta, motores)


if __name__ == "__main__":
    sys.exit(main())
