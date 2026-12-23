"""Funções comuns: ffmpeg, JSON e a chamada da IA pela assinatura (Codex ou Claude Code)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IAS = Path("trabalho/ias.json")   # gravado pelo `kit pronto`
VIDEOS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def precisa(*programas):
    for p in programas:
        if not shutil.which(p):
            sys.exit(f"falta o {p}. Instale e rode de novo.")


def rodar(cmd, binario=False, pasta=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, cwd=pasta)
    if r.returncode:
        sys.exit(f"comando falhou: {' '.join(map(str, cmd))[:300]}\n{r.stderr.decode(errors='replace')[-1200:]}")
    return r.stdout if binario else (r.stdout + r.stderr).decode(errors="replace")


def ler(caminho):
    p = Path(caminho)
    if not p.is_file():
        sys.exit(f"não achei {p}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{p} não é um JSON válido: {e}")


def gravar(caminho, dados):
    p = Path(caminho)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def videos(pasta):
    p = Path(pasta)
    if not p.is_dir():
        sys.exit(f"não achei a pasta {p}")
    return sorted(f for f in p.iterdir() if f.suffix.lower() in VIDEOS)


def fim(erros, ok):
    """Relatório padrão dos conferidores: saída 0 = APROVADO, 1 = REPROVADO."""
    for e in erros:
        print("  ERRO ", e)
    print(f"REPROVADO ({len(erros)} erro(s))" if erros else f"APROVADO: {ok}")
    return 1 if erros else 0


def _sem_repetir(pares):
    """O Python fica com a última de duas chaves iguais: um "falha" sumiria atrás de um "passa"."""
    d = dict(pares)
    if len(d) != len(pares):
        raise ValueError("a IA respondeu duas vezes a mesma coisa no JSON; a resposta não conta")
    return d


def extrai_json(texto):
    """Último objeto JSON da resposta da IA (ela às vezes escreve algo em volta)."""
    dec, achado, i = json.JSONDecoder(object_pairs_hook=_sem_repetir), None, 0
    while (i := texto.find("{", i)) >= 0:
        try:
            obj, n = dec.raw_decode(texto[i:])
        except json.JSONDecodeError:
            i += 1
            continue
        achado, i = obj, i + n
    if not isinstance(achado, dict):
        raise ValueError("a IA não devolveu JSON: " + texto[-300:])
    return achado


def voto_isento(v):
    """Só vale quem disse, com todas as letras, que não conhecia o trabalho. Sem resposta não é 'não'."""
    if v.get("conhecia") is True:
        raise ValueError("já conhecia o trabalho; o voto não conta")
    if v.get("conhecia") is not False:
        raise ValueError("não disse se já conhecia o trabalho; o voto não conta")


def motores_prontos():
    """As IAs que responderam no `kit pronto` (sem ele, as instaladas). Com uma só, o kit inteiro roda nela."""
    achados = [m for m in ("codex", "claude") if shutil.which(m)]
    if IAS.is_file():
        achados = [m for m in ler(IAS).get("respondem", []) if m in achados] or achados
    if not achados:
        sys.exit("não achei o codex nem o claude. Instale um deles e entre com a sua assinatura.")
    return achados


def perguntar(motor, pedido, imagens=(), limite=420):
    """Uma conversa NOVA e vazia no Codex ou no Claude Code, pela assinatura. Devolve o texto da resposta."""
    if motor not in ("codex", "claude"):
        raise RuntimeError(f"motor desconhecido: {motor} (use codex ou claude)")
    if not shutil.which(motor):
        raise RuntimeError(f"o {motor} não está instalado")
    # sem chave de API no ambiente: os dois programas usam só o login da assinatura
    env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "CODEX_API_KEY", "ANTHROPIC_API_KEY")}
    modelo = os.environ.get(f"ESTILO_{motor.upper()}_MODELO", "")
    with tempfile.TemporaryDirectory(prefix="estilo-") as tmp:   # pasta vazia: o leitor não vê o projeto
        copias = []
        for n, img in enumerate(imagens, 1):
            destino = Path(tmp) / f"imagem-{n}{Path(img).suffix}"
            shutil.copy(img, destino)
            copias.append(destino)
        if motor == "codex":
            saida = Path(tmp) / "resposta.txt"
            cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "read-only", "-C", tmp, "-o", str(saida)]
            cmd += ["-m", modelo] if modelo else []
            for c in copias:
                cmd += ["-i", str(c)]
            cmd += ["-"]
        else:
            if copias:
                pedido += "\n\nAbra com a ferramenta Read, antes de responder: " + ", ".join(map(str, copias))
            cmd = ["claude", "-p", "--allowedTools", "Read", "--output-format", "text"]
            cmd += ["--model", modelo] if modelo else []
        try:
            r = subprocess.run(cmd, input=pedido, capture_output=True, text=True, cwd=tmp, env=env, timeout=limite)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"o {motor} passou de {limite} s")
        texto = saida.read_text(encoding="utf-8") if motor == "codex" and saida.exists() else r.stdout
        if r.returncode or not texto.strip():
            raise RuntimeError(f"o {motor} falhou: {(r.stderr or r.stdout)[-300:]}")
        return re.sub(r"\x1b\[[0-9;]*m", "", texto).strip()
