# Estilo Viral: copia el porqué, no la apariencia

[![Estilo Viral](guia/assets/banner-es.jpg)](https://inematds.github.io/estilo-viral/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 Guía de uso: **https://inematds.github.io/estilo-viral/guia/es/** · 🛠️ [Construir desde cero (PLAYBOOK)](PLAYBOOK.es.md)

## Qué es

Copiaste los cortes, las letras y los colores de un video que se hizo viral, y el tuyo pasó desapercibido. Estilo Viral es un kit gratuito
para quienes hacen videos cortos y usan Codex o Claude Code (IA que trabajan dentro de tu computadora). Compara videos
que funcionaron con videos que fallaron, le pide a la IA que explique por qué aparece cada imagen, guarda el estilo en hasta 10 reglas y
arma el plan de tu video, con una imagen por frase. Antes de publicar, un lector que no conoce el proyecto ve solo los 3
primeros segundos y tres revisores ven el video completo. Necesitas Python, FFmpeg y una suscripción a una de las dos IA.

## Empieza por pedirle esto a la IA

```
Lee el repositorio https://github.com/inematds/estilo-viral (el README y la skill en skill/estilo-viral/SKILL.md).
Explícame en lenguaje sencillo qué hace y qué no promete. No instales ni cambies nada hasta que te dé el sí.
Cuando te dé el sí, descarga el kit, ejecuta las pruebas, crea las carpetas deram-certo y falharam y guíame paso a paso.
Las respuestas del kit están en portugués. Tradúcemelas al español.
Copia el motivo y la estructura. Nunca copies la escena, la marca ni el rostro de otra persona. No publiques nada sin preguntarme.
```

## Qué no prometemos

- Que el video se haga viral. El tema, el título, el día y la suerte influyen mucho.
- Descargar videos de otras personas. Tú proporcionas archivos que tienes permiso para usar y quedan fuera del repositorio (`trabalho/`).
- Grabar o generar escenas. El kit arma el video con las fotos, los videos y la voz que le des. El plan indica qué falta. Los generadores de video de pago **no se han probado** con este kit.

---

## Instalación técnica

**Necesitas** Python 3.10+, FFmpeg (con `ffprobe`) y `codex` o `claude` en la terminal, con la sesión de la suscripción ya iniciada (la aplicación por sí sola no basta). `kit/` solo usa la biblioteca
estándar. El ejemplo (`exemplo/montar.py`) también usa Pillow. Se probó en Linux con Python 3.12 el 23/12/2026.

```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest        # pruebas con video sintético, con una IA simulada que no consume cuota
python3 -m kit pronto      # verifica Python, FFmpeg y si tu IA responde (1 pregunta corta a cada una)
python3 -m kit --help
```

Para usar la skill en Claude Code, copia `skill/estilo-viral/` a `.claude/skills/` del proyecto. En Codex, cópiala a `~/.agents/skills/`.
Ejecuta los comandos desde la raíz de este repositorio. Las salidas del kit están en portugués.

## El proceso, de principio a fin

🧠 tú · ⚙️ programa · 🤖 Codex o Claude Code

| # | paso | comando | quién |
|---|---|---|---|
| 1 | Comparar los dos grupos (5 o más videos en cada uno) | `python3 -m kit comparar <carpeta con deram-certo/ y falharam/>` | 🧠⚙️ |
| 2 | Generar la hoja de fotogramas y la ficha, y escribir y verificar los porqués | `python3 -m kit ficha video.mp4 trabalho/ficha` → `python3 -m kit porques <ficha>.json` | ⚙️🤖 |
| 3 | Escribir hasta 10 reglas y aprobarlas | `python3 -m kit regras regras.json` | 🤖🧠 |
| 4 | Convertir el guion en un plan, con una imagen por frase | `python3 -m kit plano roteiro.txt plano.json` → `python3 -m kit conferir-plano plano.json --regras regras.json` | 🤖🧠 |
| 5 | Probar los 3 primeros segundos | `python3 -m kit gancho abertura.mp4 trabalho/gancho --assunto "Este vestido tiene un bolsillo oculto"` | 🤖 |
| 6 | Armar el video con tus fotos, videos y voz, comprobar si cumple las reglas y pasarlo por los tres revisores | `python3 -m kit montar plano.json video.mp4 --vozes <carpeta de voces>` → `python3 -m kit testar regras.json video.mp4` → `python3 -m kit juri video.mp4 regras.json trabalho/juri` | 🤖⚙️ |
| 7 | Ver el video y comentar. El comentario se usa para reescribir la regla | `python3 -m kit nota regras.json R3 "<tu comentario>" "<regla nueva>"` | 🧠⚙️ |

`--assunto` es lo que tu video quiere decir, en una frase; cambia el ejemplo por el tuyo.

Códigos de salida: `0` aprobado · `1` reprobado · `2` la IA no respondió (no cuenta como aprobación) · `3` se alcanzó el límite de 4 rondas.

- **¿Solo tienes una de las IA?** `pronto` detecta cuáles responden con tu suscripción y el kit hace todo con ellas en conversaciones separadas. Para elegir, usa `--leitor` en `gancho` y
  `--motores` en `juri` (en este orden: claridad, ritmo, estilo).
- **Montaje.** Cada escena del plan indica un `arquivo` (foto o video), un `texto` para mostrar en pantalla y, si es un video, su `inicio`. Las voces van en
  `1.wav`, `2.wav`… (o `.m4a`), una por frase. Sin `--vozes`, se genera una vista previa sin sonido.
- **Cambiar el modelo.** Usa `ESTILO_CODEX_MODELO` y `ESTILO_CLAUDE_MODELO`. Si no las defines, se usa el modelo predeterminado del programa.
- **Uso con suscripción.** El kit quita las claves de API del entorno antes de llamar a `codex` y `claude`.
- `python3 -m kit medidas` enumera las 13 medidas que puede usar una regla.

## El ejemplo (medido el 23/12/2026)

- **Muestra.** Se analizaron 42 Shorts del canal INEMA FTD que llevaban 4 días o más publicados. Se compararon los 10 más vistos (de 59 a 1.006 visualizaciones) con los 10
  menos vistos (de 0 a 8). **Ninguna de las 13 medidas distinguió los grupos** ([tabla](exemplo/comparacao.md)). Hubo 9,7 cambios de imagen por
  minuto en los más vistos y 12,9 en los menos vistos. La muestra es pequeña y de un solo canal. Sirve para mostrar el método.
- **Estilo.** El del Short más visto de la muestra, documentado en [11 fotogramas con su porqué](exemplo/porques.json) y [8 reglas](exemplo/regras.json).
- **Video nuevo con ese estilo.** [Guion](exemplo/roteiro.txt), [plan](exemplo/plano.json) y [resultado](guia/assets/exemplo.mp4),
  armado con el script `exemplo/montar.py`, con imágenes de Codex y voz generada localmente.
- **3 primeros segundos.** Codex y Claude, en conversaciones nuevas, entendieron de qué trataba el video en las cuatro versiones ([respuestas](exemplo/revisao/)).
- **Tres revisores.** Se llegó al límite de 4 rondas **sin unanimidad**. El revisor de ritmo (Claude) dijo que sí en todas. Los revisores de claridad y
  estilo (Codex) dijeron que no en todas, con calificaciones de entre 6 y 7,5. Las críticas mejoraron el video (celulares vacíos, demasiados números en
  pantalla, un ejemplo abstracto), pero al final una contradijo a la otra. En la ronda 2 se pidió mostrar un número a la vez y en la 4 se pidieron los dos juntos.
  Para eso existe el límite. A partir de ahí decide una persona. La versión publicada es la de la 4.ª ronda ([votos](exemplo/revisao/)).
- **Para volver a crear el video**, ejecuta `python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4`

## Kits que se complementan

[Estilo em Skill](https://github.com/inematds/estilo-em-skill) (video ilustrado con un estilo fijo) ·
[Teste dos 3 Segundos](https://github.com/inematds/teste-3-segundos) (¿un extraño entiende tu portada, página o texto?) ·
[Editor de Reels](https://github.com/inematds/editor-de-reels) (limpiar y finalizar tu grabación) ·
[Claude edita seu vídeo](https://github.com/inematds/claude-edita-seu-video) (edición de video grabado).

Gratis en [INEMA.CLUB](https://inema.club). Licencia MIT.
