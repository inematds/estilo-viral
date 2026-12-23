"""Testes com vídeo sintético (ffmpeg) e IA de mentira. Não gastam cota."""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from kit import comparar, comum, gancho, juri, plano, quadros, regras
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


class Regras(Base):
    def test_aprova_e_mede(self):
        f = self.grava("regras.json", REGRAS)
        self.assertEqual(quieto(regras.conferir, f)[0], 0)
        self.assertEqual(quieto(regras.testar, f, self.rapido)[0], 0)
        self.assertEqual(quieto(regras.testar, f, self.lento)[0], 1)

    def test_teto_de_regras_e_falta_de_porque(self):
        muitas = {"regras": [{**REGRAS["regras"][0], "id": f"R{i}"} for i in range(11)]}
        self.assertTrue(any("teto" in e for e in regras.erros_das_regras(muitas)))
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


class ComIA(Base):
    """A IA é trocada por respostas prontas: aqui se testa a decisão do kit, não o modelo."""

    def test_gancho_entendeu_ou_nao(self):
        for entendeu, saida in ((True, 0), (False, 1)):
            with mock.patch.object(gancho, "perguntar", side_effect=["é sobre cores", json.dumps({"entendeu": entendeu, "o_que_faltou": "x"})]) as m:
                self.assertEqual(quieto(gancho.testar, self.rapido, self.d / "g", "cores")[0], saida)
                self.assertNotIn("cores", m.call_args_list[0].args[1])   # o leitor nunca recebe o assunto

    def test_gancho_sem_ia_nao_aprova(self):
        with mock.patch.object(gancho, "perguntar", side_effect=RuntimeError("sem login")):
            self.assertEqual(quieto(gancho.testar, self.rapido, self.d / "g2", "cores")[0], 2)

    def test_juri_precisa_dos_tres(self):
        f, sim, nao = self.grava("j.json", REGRAS), '{"aprova": true, "nota": 9, "defeitos": []}', '{"aprova": false, "nota": 4, "defeitos": []}'
        with mock.patch.object(juri, "perguntar", return_value=sim):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j1")[0], 0)
        with mock.patch.object(juri, "perguntar", side_effect=[sim, nao, sim]):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j2")[0], 1)
        with mock.patch.object(juri, "perguntar", side_effect=[sim, RuntimeError("cota"), sim]):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "j3")[0], 2)

    def test_juri_para_no_teto(self):
        f = self.grava("t.json", REGRAS)
        for n in range(1, juri.TETO + 1):
            comum.gravar(self.d / f"teto/rodada-{n}.json", {})
        with mock.patch.object(juri, "perguntar", side_effect=AssertionError("não devia chamar a IA")):
            self.assertEqual(quieto(juri.rodar_juri, self.rapido, f, self.d / "teto")[0], 3)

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
