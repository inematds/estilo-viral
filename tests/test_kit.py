"""Testes com vídeo sintético (ffmpeg) e IA de mentira. Não gastam cota."""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from kit import comparar, comum, duelo, gancho, juri, montar, plano, pronto, quadros, regras
from kit.__main__ import main
from kit.medir import MEDIDAS, medir


def quieto(f, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = f(*a, **k)
    return r, b.getvalue()


def video(destino, cores, seg=1.0, som=True):
    """Um bloco de cor por cena: os cortes são conhecidos."""
    ent, n = [], len(cores)
    for c in cores:
        ent += ["-f", "lavfi", "-i", f"color=c={c}:s=180x320:r=30:d={seg}"]
    filtro = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    cmd = ["ffmpeg", "-v", "error", "-y", *ent]
    if som:
        cmd += ["-f", "lavfi", "-i", f"sine=f=440:d={seg * n}"]
    cmd += ["-filter_complex", filtro, "-map", "[v]"] + (["-map", f"{n}:a", "-c:a", "aac"] if som else []) + ["-pix_fmt", "yuv420p", str(destino)]
    subprocess.run(cmd, check=True)
    return destino


REGRAS = {"estilo": "t", "regras": [
    {"id": "R1", "regra": "troca rápida", "por_que": "segura o olho", "origem": "comparação", "conferir": {"medida": "trocas_por_min", "min": 30}},
    {"id": "R2", "regra": "nada parado", "por_que": "tela parada solta o dedo", "origem": "comparação", "conferir": {"medida": "maior_parado_s", "max": 2}},
    {"id": "R3", "regra": "som logo", "por_que": "silêncio parece erro", "origem": "ficha", "conferir": {"medida": "som_comeca_s", "max": 0.3}},
    {"id": "R4", "regra": "manchete diz o assunto", "por_que": "quem não entende sai", "origem": "ficha", "conferir": {"olho": "dá para entender sem som?"}}]}

SIM = json.dumps({"aprova": True, "do_que_e": "cores", "so_imagens": True, "conhecia": False, "nota": 9, "defeitos": [], "regras": {f"R{i}": "passa" for i in range(1, 5)}}, ensure_ascii=False)
NAO = SIM.replace('"aprova": true', '"aprova": false')


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._t = tempfile.TemporaryDirectory()
        cls.d = Path(cls._t.name)
        cls.rapido = video(cls.d / "rapido.mp4", ["red", "blue", "green", "yellow", "white", "black"])
        cls.lento = video(cls.d / "lento.mp4", ["gray"], 6.0, som=False)

    @classmethod
    def tearDownClass(cls):
        cls._t.cleanup()

    def grava(self, nome, dados):
        comum.gravar(self.d / nome, dados)
        return self.d / nome


class Medir(Base):
    def test_conta_os_cortes_certos(self):
        r = medir(self.rapido)
        self.assertEqual(r["cortes_s"], [1.0, 2.0, 3.0, 4.0, 5.0])
        self.assertEqual(r["medidas"]["trocas_por_min"], 50.0)
        self.assertEqual(r["medidas"]["trocas_3s"], 3)

    def test_video_parado_e_sem_som(self):
        m = medir(self.lento)["medidas"]
        self.assertEqual(m["trocas_por_min"], 0)
        self.assertGreater(m["maior_parado_s"], 5)
        self.assertIsNone(m["volume_lufs"])

    def test_todas_as_medidas_saem(self):
        self.assertEqual(set(medir(self.rapido)["medidas"]), set(MEDIDAS))

    def test_movimento_rapido_nao_vira_corte(self):
        f = self.d / "mov.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=180x320:r=30:d=4", "-pix_fmt", "yuv420p", str(f)], check=True)
        self.assertEqual(medir(f)["cortes_s"], [])


    def test_dissolvencia_conta_como_troca(self):
        f = self.d / "suave.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=180x320:r=30:d=4", "-f", "lavfi", "-i", "color=c=blue:s=180x320:r=30:d=4",
                        "-filter_complex", "xfade=transition=fade:duration=0.8:offset=3", "-pix_fmt", "yuv420p", str(f)], check=True)
        c = medir(f)["cortes_s"]
        self.assertEqual(len(c), 1)
        self.assertAlmostEqual(c[0], 3.4, delta=0.4)


class Comparar(unittest.TestCase):
    def grupo(self, valores):
        return [{"medidas": {**{k: 1 for k in MEDIDAS}, "trocas_por_min": v}} for v in valores]

    def test_separa_e_nao_separa(self):
        l = {x["medida"]: x for x in comparar.comparar(self.grupo([30, 31, 32, 33, 34]), self.grupo([5, 6, 7, 8, 9]))}
        self.assertEqual((l["trocas_por_min"]["separacao"], l["trocas_por_min"]["leitura"]), (1.0, "pista forte"))
        self.assertEqual(l["brilho"]["leitura"], "não separa")

    def test_poucos_videos_nao_viram_pista(self):
        l = comparar.comparar(self.grupo([30, 31]), self.grupo([1, 2]))
        self.assertTrue(all(x["leitura"] == "poucos vídeos" for x in l))
        self.assertIn("Poucos vídeos", comparar.relatorio(l, 2, 2))


class Porques(Base):
    BOM = {"tempo_s": 0.1, "parte": "gancho", "o_que_vejo": "um relógio girando bem perto", "por_que_esta_ali": "o tempo é o assunto e o relógio diz isso sem som",
           "o_que_perde_sem": "a pessoa não sabe do que se trata"}

    def test_ficha_nasce_vazia_e_reprova(self):
        quieto(quadros.ficha, self.rapido, self.d / "f")
        self.assertTrue((self.d / "f/rapido-folha.jpg").stat().st_size > 1000)
        self.assertEqual(quieto(quadros.conferir, self.d / "f/rapido-porques.json")[0], 1)

    def test_folha_nao_tem_buraco(self):
        for dur, cortes in ((17.2, [2.8, 4.4]), (60.0, []), (6.0, [1, 2, 3, 4, 5])):
            ts = quadros.tempos_do_video({"medidas": {"duracao_s": dur}, "cortes_s": cortes})
            vao = max(.9, dur / 30)
            self.assertTrue(all(b - a <= vao + .02 for a, b in zip(ts, ts[1:] + [dur])), ts)
            self.assertLessEqual(len(ts), 48)

    def test_aprova_porque_de_verdade(self):
        self.assertEqual(quieto(quadros.conferir, self.grava("ok.json", {"itens": [self.BOM]}))[0], 0)

    def test_reprova_porque_vazio_e_repetido(self):
        ruim = {**self.BOM, "por_que_esta_ali": "porque chama atenção"}
        self.assertEqual(quieto(quadros.conferir, self.grava("r.json", {"itens": [ruim]}))[0], 1)
        self.assertIn("igual ao de", quieto(quadros.conferir, self.grava("i.json", {"itens": [self.BOM, {**self.BOM, "tempo_s": 2}]}))[1])


    def test_enfeite_sai_do_plano_sem_reprovar(self):
        enfeite = {"tempo_s": 2, "parte": "transição", "o_que_vejo": "faíscas voando sobre a tela", "o_que_perde_sem": "Nada."}
        r, txt = quieto(quadros.conferir, self.grava("e.json", {"itens": [self.BOM, enfeite]}))
        self.assertEqual(r, 0)
        self.assertIn("faíscas", txt)
        self.assertEqual(quieto(quadros.conferir, self.grava("e2.json", {"itens": [enfeite]}))[0], 1)

    def test_como_se_move_so_e_cobrado_na_ficha_nova(self):
        self.assertEqual(quieto(quadros.conferir, self.grava("m.json", {"itens": [{**self.BOM, "como_se_move": ""}]}))[0], 1)
        self.assertEqual(quieto(quadros.conferir, self.grava("m.json", {"itens": [{**self.BOM, "como_se_move": "entra por baixo em meio segundo"}]}))[0], 0)

    def test_repeticao_separa_estilo_de_um_video_so(self):
        a = self.grava("ra.json", {"video": "a.mp4", "id": "a", "itens": [{**self.BOM, "momento": "Virada"}, {**self.BOM, "momento": "receita", "por_que_esta_ali": "mostra o preparo que a manchete prometeu"}]})
        b = self.grava("rb.json", {"video": "b.mp4", "id": "b", "itens": [{**self.BOM, "momento": "virada "}]})
        r, txt = quieto(quadros.repeticao, [a, b])
        self.assertEqual(r, 0)
        self.assertIn("virada (2 de 2 vídeos)", txt)
        self.assertIn("receita (só em a.mp4)", txt)
        self.assertEqual(quieto(quadros.repeticao, [a])[0], 1)
        self.assertEqual(quieto(quadros.repeticao, [a, a])[0], 1)   # o mesmo vídeo duas vezes não é repetição
        x, y = (self.grava(f"r{i}.json", {"video": "video.mp4", "id": i, "itens": [{**self.BOM, "momento": "virada"}]}) for i in "xy")
        self.assertEqual(quieto(quadros.repeticao, [x, y])[0], 0)   # mesmo nome, conteúdo diferente
        vazia = self.grava("rv.json", {"video": "v.mp4", "id": "v", "itens": [{"momento": "virada", "o_que_perde_sem": ""}]})
        self.assertEqual(quieto(quadros.repeticao, [b, vazia])[0], 1)
        velha = self.grava("rb1.json", {"video": "b.mp4", "itens": [{**self.BOM, "momento": "virada"}]})   # a mesma b.mp4, na ficha da 1.0
        r, txt = quieto(quadros.repeticao, [b, velha])
        self.assertEqual(r, 1)
        self.assertIn("sem 'id'", txt)

    def test_ficha_nao_se_mistura_com_a_de_outro_video_do_mesmo_nome(self):
        (self.d / "outra").mkdir(exist_ok=True)
        (self.d / "outra/rapido.mp4").write_bytes(self.lento.read_bytes())
        quieto(quadros.ficha, self.rapido, self.d / "fm")
        with self.assertRaises(SystemExit):
            quieto(quadros.ficha, self.d / "outra/rapido.mp4", self.d / "fm")
        self.grava("fv/rapido-porques.json", {"video": "rapido.mp4", "itens": []})   # ficha da 1.0, sem id
        with self.assertRaises(SystemExit):
            quieto(quadros.ficha, self.rapido, self.d / "fv")

    def test_exemplo_da_versao_1_continua_valendo(self):
        ex = Path(__file__).parent.parent / "exemplo"
        self.assertEqual(quieto(quadros.conferir, ex / "porques.json")[0], 0)
        self.assertEqual(quieto(regras.conferir, ex / "regras.json")[0], 0)


class Regras(Base):
    def test_regra_que_so_diz_como_se_sente(self):
        d = {"regras": [{**REGRAS["regras"][0], "regra": "visual premium e moderno"}]}
        self.assertTrue(any("como se sente" in e for e in regras.erros_das_regras(d)))

    def test_nota_recusa_regra_frouxa(self):
        f = self.grava("fr.json", REGRAS)
        antes = f.read_text()
        self.assertEqual(quieto(regras.nota, f, "R1", "ficou corrido", "troca mais calma", reprovado=self.rapido)[0], 1)
        self.assertEqual(f.read_text(), antes)   # frouxa não é gravada
        self.assertEqual(quieto(main, ["nota", str(f), "R1", "ficou corrido", "troca mais calma", "--min", "10", "--max", "40", "--reprovado", str(self.rapido)])[0], 0)
        d = json.loads(f.read_text())
        self.assertEqual((d["regras"][0]["conferir"]["max"], d["historico"][0]["conferir_antes"]["min"]), (40, 30))
        antes = f.read_text()
        self.assertEqual(quieto(regras.nota, f, "R4", "x", "y", reprovado=self.rapido)[0], 2)
        for ruim in ({"reprovado": self.rapido}, {"olho": "tem número?"}, {"reprovado": self.rapido, "olho": "  "}, {"reprovado": self.rapido, "olho": "Dá para  entender sem som?"}):
            with self.assertRaises(SystemExit):   # --barra sem vídeo, sem pergunta, com pergunta em branco ou com a antiga
                regras.nota(f, "R4", "x", "y", barra=True, **ruim)
        with self.assertRaises(SystemExit):
            regras.nota(f, "R4", "x", "y", olho=" ")
        self.assertEqual(quieto(regras.nota, f, "R4", "x", "visual premium")[0], 1)
        self.assertEqual(quieto(regras.nota, f, "R1", "x", "y", minimo=float("nan"))[0], 1)
        self.assertEqual(quieto(regras.nota, f, "R1", "x", "y", minimo=50, maximo=20)[0], 1)
        with self.assertRaises(SystemExit):
            regras.nota(f, "R4", "x", "y", reprovado=self.d / "nao-existe.mp4", barra=True)
        self.assertEqual(f.read_text(), antes)   # nenhum desses casos grava
        self.assertEqual(quieto(regras.nota, f, "R4", "x", "y", reprovado=self.rapido, olho="tem número?", barra=True)[0], 0)
        self.assertEqual(json.loads(f.read_text())["regras"][3]["conferir"]["olho"], "tem número?")
        with self.assertRaises(SystemExit):
            regras.nota(f, "R4", "x", "y", minimo=1)

    def test_aprova_e_mede(self):
        f = self.grava("regras.json", REGRAS)
        self.assertEqual(quieto(regras.conferir, f)[0], 0)
        self.assertEqual(quieto(regras.testar, f, self.rapido)[0], 0)
        self.assertEqual(quieto(regras.testar, f, self.lento)[0], 1)

    def test_teto_de_regras_e_falta_de_porque(self):
        muitas = {"regras": [{**REGRAS["regras"][0], "id": f"R{i}"} for i in range(11)]}
        self.assertTrue(any("teto" in e for e in regras.erros_das_regras(muitas)))
        self.assertTrue(any("mesmo id" in e for e in regras.erros_das_regras({"regras": [REGRAS["regras"][0], {**REGRAS["regras"][1], "id": "r1"}]})))
        sem = {"regras": [{**r, "por_que": ""} for r in REGRAS["regras"]]}
        self.assertTrue(any("por_que" in e for e in regras.erros_das_regras(sem)))

    def test_nota_reescreve_sem_acumular(self):
        f = self.grava("n.json", REGRAS)
        quieto(regras.nota, f, "R4", "não entendi a manchete", "manchete com quem + o quê")
        d = json.loads(f.read_text())
        self.assertEqual(len(d["regras"]), 4)
        self.assertEqual((d["regras"][3]["regra"], d["historico"][0]["antes"]), ("manchete com quem + o quê", "manchete diz o assunto"))
        with self.assertRaises(SystemExit):
            regras.nota(f, "R99", "x", "y")


class Plano(Base):
    def test_uma_imagem_por_frase(self):
        r, s = self.d / "roteiro.txt", self.d / "plano.json"
        r.write_text("Primeira frase. Segunda frase? Terceira!")
        quieto(plano.criar, r, s)
        d = json.loads(s.read_text())
        self.assertEqual([c["fala"] for c in d["cenas"]], ["Primeira frase.", "Segunda frase?", "Terceira!"])
        self.assertEqual(quieto(plano.conferir, s)[0], 1)
        for n, c in enumerate(d["cenas"]):
            c.update(imagem=f"img {n}", origem="código", como_fazer="desenhar", por_que="mostra a frase", regra="R1", transicao="corte")
        comum.gravar(s, d)
        rg = self.grava("rg.json", REGRAS)
        self.assertEqual(quieto(plano.conferir, s, rg)[0], 0)
        d["cenas"][1]["imagem"], d["cenas"][2]["regra"] = "img 0", "R9"
        comum.gravar(s, d)
        saida = quieto(plano.conferir, s, rg)[1]
        self.assertIn("repete a imagem", saida)
        self.assertIn("'R9' não existe", saida)


    def test_pedidos_servem_em_qualquer_gerador(self):
        (self.d / "pg").mkdir()
        base = {"imagem": "uma vendedora dobra um vestido", "como_fazer": "luz de janela, plano médio", "por_que": "mostra o cuidado com a peça", "origem": "gerar"}
        p = self.grava("pg/plano.json", {"cenas": [
            {**base, "n": 1, "fala": "Olha este vestido."}, {**base, "n": 2, "fala": "uma dez palavras aqui para dar mais de três segundos hoje", "gerar_como": "video"},
            {**base, "n": 3, "fala": "Fim.", "origem": "gravar"}]})
        r, txt = quieto(main, ["pedidos", str(p)])
        self.assertEqual(r, 1)
        self.assertIn("1 imagem(ns) e 1 vídeo(s)", txt)
        md = (self.d / "pg/pedidos.md").read_text()
        self.assertIn("geradas/cena-1.png", md)
        self.assertIn("geradas/cena-2.mp4", md)
        self.assertIn("Duração: 5 segundos", md)
        self.assertNotIn("Cena 3", md)
        (self.d / "pg/geradas/cena-1.webp").write_bytes(b"x")
        (self.d / "pg/geradas/cena-2.png").write_bytes(b"x")   # foto não serve para uma cena de vídeo
        self.assertEqual(quieto(plano.pedidos, p)[0], 1)
        self.assertEqual([c.get("arquivo") for c in json.loads(p.read_text())["cenas"]], ["geradas/cena-1.webp", None, None])
        (self.d / "pg/geradas/cena-2.mp4").write_bytes(b"x")
        self.assertEqual(quieto(plano.pedidos, p)[0], 0)
        d = json.loads(p.read_text())
        d["cenas"][0]["gerar_como"] = "vídeo"   # mudou de ideia: a foto que está no plano não serve mais
        comum.gravar(p, d)
        r, txt = quieto(plano.pedidos, p)
        self.assertEqual((r, "não serve" in txt, "APROVADO" in txt), (1, True, False))
        d["cenas"][0]["gerar_como"] = ""        # vazio é imagem
        comum.gravar(p, d)
        self.assertEqual(quieto(plano.pedidos, p)[0], 0)
        (self.d / "pg/geradas/cena-2.mp4").unlink()
        r, txt = quieto(plano.pedidos, p)
        self.assertEqual((r, "não existe mais" in txt, "APROVADO" in txt), (1, True, False))
        self.assertIn("geradas/cena-2.mp4", (self.d / "pg/pedidos.md").read_text())
        ruim = self.grava("pg/ruim.json", {"cenas": [{**base, "n": 1, "fala": "Oi.", "gerar_como": "filme"}]})
        self.assertEqual(quieto(plano.pedidos, ruim)[0], 1)
        self.assertIn("'gerar_como'", quieto(plano.conferir, ruim)[1])


class Montar(Base):
    def setUp(self):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.rapido), "-frames:v", "1", str(self.d / "foto.png")], check=True)
        for n in (1, 2):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=300:d=1.2", str(self.d / f"{n}.wav")], check=True)
        self.p = self.grava("montar.json", {"cenas": [
            {"n": 1, "fala": "Olha: 100% do 'teste'.", "arquivo": "foto.png", "texto": "Você viu? Preço: 50%"},
            {"n": 2, "fala": "Agora um vídeo.", "arquivo": "rapido.mp4", "inicio": 1}]})

    def test_foto_e_video_com_voz(self):
        s = self.d / "final.mp4"
        self.assertEqual(quieto(montar.montar, self.p, s, self.d)[0], 0)
        m = medir(s)["medidas"]
        self.assertAlmostEqual(m["duracao_s"], 2.9, delta=.25)
        self.assertGreater(m["volume_lufs"], -20)
        self.assertIn("1080,1920", comum.rodar(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", s]))

    def test_acento_nao_come_letra(self):
        """O drawtext do ffmpeg 6.1 perdia uma letra por acento: "NÃO PARA NA" saía "NÃO PARA N"."""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=270x480", "-frames:v", "1", str(self.d / "preto.png")], check=True)
        largura = {}
        for t in ("ÃÃÃÃ OO", "AAAA OO"):
            p = self.grava("ac.json", {"cenas": [{"n": 1, "fala": "", "arquivo": "preto.png", "texto": t}]})
            quieto(montar.montar, p, self.d / "ac.mp4")
            q = comum.rodar(["ffmpeg", "-v", "error", "-i", self.d / "ac.mp4", "-frames:v", "1", "-vf", "scale=270:480", "-pix_fmt", "gray", "-f", "rawvideo", "-"], binario=True)
            cols = [x for x in range(270) if any(q[y * 270 + x] > 90 for y in range(240))]
            largura[t] = cols[-1] - cols[0]
        self.assertAlmostEqual(largura["ÃÃÃÃ OO"], largura["AAAA OO"], delta=6)

    def test_sem_arquivo_nao_monta(self):
        p = self.grava("falta.json", {"cenas": [{"n": 1, "fala": "Oi.", "arquivo": "nao-existe.jpg"}, {"n": 2, "fala": "Oi.", "como_fazer": "filmar a loja"}]})
        r, txt = quieto(montar.montar, p, self.d / "x.mp4")
        self.assertEqual(r, 1)
        self.assertIn("filmar a loja", txt)
        self.assertFalse((self.d / "x.mp4").exists())


class ComIA(Base):
    """A IA é trocada por respostas prontas: aqui se testa a decisão do kit, não o modelo."""

    def test_gancho_entendeu_ou_nao(self):
        for entendeu, saida in ((True, 0), (False, 1)):
            with mock.patch.object(gancho, "perguntar", side_effect=["é sobre cores", json.dumps({"entendeu": entendeu, "o_que_faltou": "x"})]) as m:
                self.assertEqual(quieto(gancho.testar, self.rapido, self.d / "g", "cores")[0], saida)
                self.assertNotIn("cores", m.call_args_list[0].args[1])   # o leitor nunca recebe o assunto

    def test_gancho_aceita_imagem_parada(self):
        foto = self.d / "abertura.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.rapido), "-frames:v", "1", str(foto)], check=True)
        with mock.patch.object(gancho, "perguntar", side_effect=["é sobre cores", '{"entendeu": true}']) as m:
            self.assertEqual(quieto(gancho.testar, foto, self.d / "gi", "cores")[0], 0)
        self.assertIn("primeira imagem", m.call_args_list[0].args[1])
        self.assertFalse((self.d / "gi/gancho.mp4").exists())

    def test_quem_ja_conhecia_nao_vota(self):
        f = self.grava("co.json", REGRAS)
        with mock.patch.object(juri, "perguntar", return_value='{"aprova": true, "conhecia": true}'):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "jc")[0], 2)

    def test_estilo_confere_regra_por_regra(self):
        v = juri.ler_voto("estilo", "codex", {"aprova": True, "conhecia": False, "nota": 8, "defeitos": [], "regras": {"r1": "passa", "R2": "Falha", "R3": "não conferido"}}, ["R1", "R2", "R3"])
        self.assertEqual((v["aprova"], v["regras"]["R3"], v.get("falhou")), (False, "não conferido", None))
        sim = {"aprova": True, "conhecia": False, "nota": 8, "defeitos": [], "regras": {"R1": "passa"}}
        self.assertTrue(juri.ler_voto("estilo", "codex", sim, ["R1"])["aprova"])
        for ruim in ({"regras": None}, {"regras": {"R1": "não conferido"}}, {"conhecia": "true"}, {"aprova": "sim"}, {"nota": None}, {"defeitos": ["feio"]}, {"defeitos": [{"defeito": "x"}]}, {"defeitos": [{"tempo_s": "1", "defeito": "x", "conserto": "y"}]}, {"defeitos": [{"tempo_s": 1, "defeito": True, "conserto": "y"}]}, {"defeitos": [{"tempo_s": 1, "defeito": "x", "conserto": " "}]}, {"regras": {"R1": "falha", "r1": "passa"}}):
            self.assertIn("falhou", juri.ler_voto("estilo", "codex", {**sim, **ruim}, ["R1"]))
        self.assertIn("falhou", juri.ler_voto("estilo", "codex", sim, ["R1", "R2"]))
        self.assertIn("falhou", juri.ler_voto("clareza", "codex", sim, ["R1"]))

    def test_imagens_sozinhas_e_pergunta_nao_reprovacao(self):
        f = self.grava("si.json", REGRAS)
        with mock.patch.object(juri, "perguntar", return_value=SIM.replace('"so_imagens": true', '"so_imagens": false')):
            r, txt = quieto(juri.rodar_juri, self.rapido, f, self.d / "si")
        self.assertEqual(r, 0)
        self.assertIn("não contam a história sozinhas", txt)
        self.assertIn("Som e movimento: NÃO CONFERIDOS", txt)

    def test_mesmo_nao_duas_vezes_pede_outro_metodo(self):
        f = self.grava("mm.json", REGRAS)
        with mock.patch.object(juri, "perguntar", return_value=NAO.replace('"R4": "passa"', '"R4": "falha"')):
            self.assertNotIn("mude o jeito", quieto(juri.rodar_juri, self.rapido, f, self.d / "mm")[1])
            txt = quieto(juri.rodar_juri, self.rapido, f, self.d / "mm")[1]
        self.assertIn("mude o jeito", txt)
        self.assertIn("R4 falhou nas duas", txt)

    def test_duelo_e_cego(self):
        for letra, melhor, saida in (("A", "A", 0), ("B", "A", 1), ("B", "B", 0), ("A", "empate", 1)):
            with mock.patch.object(duelo, "perguntar", return_value=json.dumps({"melhor": melhor, "conhecia": False})) as m:
                self.assertEqual(quieto(duelo.rodar_duelo, self.rapido, self.lento, self.d / "du", "codex", lambda _: letra)[0], saida)
            pedido = m.call_args.args[1]
            self.assertFalse(any(x in pedido for x in ("rapido", "lento", "referência", "seu vídeo")))
        for ruim in ('{"melhor": "A", "conhecia": true}', '{"melhor": "A"}', '{"melhor": "A", "conhecia": "true"}', '{"melhor": "os dois", "conhecia": false}'):
            with mock.patch.object(duelo, "perguntar", return_value=ruim):
                self.assertEqual(quieto(duelo.rodar_duelo, self.rapido, self.lento, self.d / "du2", "codex")[0], 2)

    def test_gancho_juiz_mudo_e_abertura_curta(self):
        with mock.patch.object(gancho, "perguntar", side_effect=["é sobre cores", "{}"]):
            self.assertEqual(quieto(gancho.testar, self.rapido, self.d / "gm", "cores", "codex")[0], 2)
        curta = video(self.d / "curta.mp4", ["red"], 1.5)
        with self.assertRaises(SystemExit):
            quieto(gancho.testar, curta, self.d / "gc", "cores", "codex")
        quase = self.d / "quase.mp4"   # 2,96 s de imagem com som mais longo: não são 3 segundos
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=180x320:r=25:d=2.96", "-f", "lavfi", "-i", "sine=d=4", "-c:a", "aac", "-pix_fmt", "yuv420p", str(quase)], check=True)
        with self.assertRaisesRegex(SystemExit, "2.96"):
            quieto(gancho.preparar, quase, self.d / "gq")
        exata = self.d / "exata.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=180x320:r=24:d=3", "-pix_fmt", "yuv420p", str(exata)], check=True)
        quieto(gancho.preparar, exata, self.d / "ge")
        ralo = self.d / "ralo.mp4"   # 1 quadro por segundo: o de 2,8 s não existe
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=180x320:r=1:d=3", "-pix_fmt", "yuv420p", str(ralo)], check=True)
        with self.assertRaisesRegex(SystemExit, "NÃO TESTADO"):
            quieto(gancho.preparar, ralo, self.d / "gr")

    def test_gancho_sem_ia_nao_aprova(self):
        with mock.patch.object(gancho, "perguntar", side_effect=RuntimeError("sem login")):
            self.assertEqual(quieto(gancho.testar, self.rapido, self.d / "g2", "cores")[0], 2)

    def test_juri_precisa_dos_tres(self):
        f, sim, nao = self.grava("j.json", REGRAS), SIM, NAO
        with mock.patch.object(juri, "perguntar", return_value=sim):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j1")[0], 0)
        with mock.patch.object(juri, "perguntar", side_effect=[sim, nao, sim]):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j2")[0], 1)
        with mock.patch.object(juri, "perguntar", side_effect=[sim, RuntimeError("cota"), sim]):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j3")[0], 2)

    def test_uma_ia_so_faz_os_tres_papeis(self):
        f = self.grava("u.json", REGRAS)
        with mock.patch.object(comum, "IAS", self.d / "nada.json"), mock.patch.object(comum.shutil, "which", side_effect=lambda p: "/x" if p in ("claude", "ffmpeg", "ffprobe") else None), \
                mock.patch.object(juri, "perguntar", return_value=SIM) as m:
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "ju")[0], 0)
        self.assertEqual([c.args[0] for c in m.call_args_list], ["claude"] * 3)

    def test_pronto_guarda_so_quem_responde(self):
        ias = self.d / "ias.json"
        def pergunta(ia, *a, **k):
            if ia == "codex":
                raise RuntimeError("sem assinatura")
            return "ok"
        with mock.patch.object(pronto, "IAS", ias), mock.patch.object(comum, "IAS", ias), mock.patch.object(pronto, "perguntar", side_effect=pergunta), \
                mock.patch.object(comum.shutil, "which", return_value="/x"):
            r, txt = quieto(pronto.conferir)
            self.assertEqual((r, comum.motores_prontos()), (0, ["claude"]))
            self.assertIn("não respondeu", txt)
            with mock.patch.object(pronto, "perguntar", side_effect=RuntimeError("fora")):
                self.assertEqual(quieto(pronto.conferir)[0], 1)

    def test_juri_para_no_teto(self):
        f = self.grava("t.json", REGRAS)
        for n in range(1, juri.TETO + 1):
            comum.gravar(self.d / f"teto/rodada-{n}.json", {})
        with mock.patch.object(juri, "perguntar", side_effect=AssertionError("não devia chamar a IA")):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "teto")[0], 3)

    def test_resposta_dupla_no_json_nao_conta(self):
        with self.assertRaisesRegex(ValueError, "duas vezes"):
            comum.extrai_json('{"aprova": true, "regras": {"R1": "falha", "R1": "passa"}}')
        f = self.grava("rd.json", REGRAS)
        with mock.patch.object(juri, "perguntar", return_value=SIM.replace('"R1": "passa"', '"R1": "falha", "R1": "passa"')):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "rd")[0], 2)

    def test_json_no_meio_do_texto_e_chave_fora(self):
        self.assertEqual(comum.extrai_json('claro!\n```json\n{"aprova": true, "x": {"y": 1}}\n```')["x"]["y"], 1)
        with self.assertRaises(ValueError):
            comum.extrai_json("não sei")
        visto = {}
        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "x", "ANTHROPIC_API_KEY": "y"}), mock.patch.object(comum.shutil, "which", return_value="/x"), \
                mock.patch.object(comum.subprocess, "run", side_effect=lambda *a, **k: visto.update(k["env"]) or subprocess.CompletedProcess(a, 0, "oi", "")):
            self.assertEqual(comum.perguntar("claude", "oi"), "oi")
        self.assertFalse({"OPENAI_API_KEY", "ANTHROPIC_API_KEY"} & set(visto))


class Comando(Base):
    def test_linha_de_comando(self):
        self.assertIn("trocas_por_min", quieto(main, ["medidas"])[1])
        self.assertIn("50.0", quieto(main, ["medir", str(self.rapido)])[1])


if __name__ == "__main__":
    unittest.main()
