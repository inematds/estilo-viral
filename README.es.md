# Estilo Viral: copia el porqué, no la apariencia

[![Estilo Viral](guia/assets/banner-es.jpg)](https://inematds.github.io/estilo-viral/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 Guía de uso: **https://inematds.github.io/estilo-viral/guia/es/** · 🛠️ [Construir desde cero (PLAYBOOK)](PLAYBOOK.es.md)

🎬 Video: [¿Copiaste la edición y no funcionó? Copia el motivo de cada imagen con Estilo Viral](https://www.youtube.com/watch?v=RI-WfXVd7yA) (3 min 30 s, en portugués)

## Qué es

Copiaste los cortes, las letras y los colores de un video que se hizo viral, pero el tuyo no despegó. Estilo Viral es un kit gratuito
para quienes hacen videos cortos y usan Codex o Claude Code (IA que trabajan en tu computadora). Compara videos que funcionaron
con videos que fallaron, le pide a la IA que explique por escrito por qué aparece cada imagen, guarda el estilo en hasta 10 reglas
y arma el plan de tu video, con una imagen por frase. Antes de publicar, un lector que no conoce el proyecto ve solo los 3
primeros segundos, y tres revisores miran el video completo. Necesitas Python, FFmpeg y una suscripción a una de las dos IA.

## Empieza pidiéndole a la IA

```
Lee el repositorio https://github.com/inematds/estilo-viral (el README y la skill en skill/estilo-viral/SKILL.md).
Explícame con palabras sencillas qué hace y qué no promete. No instales ni cambies nada hasta que te diga que sí.
Cuando te diga que sí, descarga el kit, ejecuta las pruebas, crea las carpetas deram-certo y falharam y guíame paso a paso.
Las respuestas del kit están en portugués. Tradúcemelas al español.
Copia el motivo y la estructura, nunca la escena, la marca ni el rostro de otra persona. No publiques nada sin preguntarme.
```

## Qué no prometemos

- Que el video se vuelva viral. El tema, el título, el día y la suerte influyen mucho.
- Descargar videos de otras personas. Tú entregas archivos que puedes usar y estos quedan fuera del repositorio (`trabalho/`).
- Filmar o generar escenas por su cuenta. El kit arma el video con las fotos, los videos y la voz que le entregues. El plan te dice qué falta y `pedidos` prepara el texto para que lo pegues en un generador. Probamos una imagen hecha con Codex, desde el pedido hasta el montaje. **Todavía no hemos probado un generador de video** con este kit.

## Cuánto cuesta

La guía y el kit son gratuitos. Necesitas tener una suscripción de pago de Codex o de Claude Code (con una basta; consulta el precio en el sitio oficial). El kit no cobra por uso: la IA gasta el límite de tu plan. Solo hay un costo extra si generas escenas en un servicio de pago.

- **🧠 IA:** Escribe los porqués, las reglas y el plan. También hace la prueba de los 3 segundos y el papel de los tres revisores. Todo gasta el límite de tu plan.
- **⚙️ Programa, sin IA:** Mide y compara videos, saca fotogramas, revisa las reglas y el plan, escribe los prompts de escena y arma el video. Se ejecuta en tu computadora, sin gastar IA.
- **🔌 Servicio externo:** El kit no llama a ninguna API de pago. Si falta una escena, llevas el prompt al generador que prefieras. Ese generador puede cobrar, y la cuenta es tuya.

## Qué incluye el kit

Este kit te ayuda a descubrir por qué funciona la edición de un video corto y a aplicar ese estilo al tuyo, con reglas claras y pruebas antes de publicar. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Comparador de videos](kit/comparar.py)**: mide 13 aspectos de la edición y muestra qué distingue a los videos que funcionaron de los que fallaron. Los resultados sirven como pistas.
- **[Ficha del porqué](kit/quadros.py)**: extrae los fotogramas del video, prepara la ficha que completa la IA e identifica lo que se repite en dos o más videos.
- **[Reglas del estilo](kit/regras.py)**: revisa hasta 10 reglas, comprueba si tu video las cumple y ajusta una regla a partir de tus comentarios.
- **[Plan y pedidos para generar escenas](kit/plano.py)**: divide el guion en frases, exige una imagen para cada una y redacta los pedidos para generar las escenas que faltan.
- **[Prueba de los 3 segundos](kit/gancho.py)**: muestra solo el inicio a una IA que no conoce el proyecto y te dice si entendió de qué trata el video.
- **[Montaje del video](kit/montar.py)**: combina tus fotos, videos y voz en un video vertical con un título y subtítulos. Si todavía no hay voz, genera una vista previa sin sonido.
- **[Tres revisores de IA](kit/juri.py)**: evalúan la claridad, el ritmo y el estilo a partir de fotogramas fijos, en hasta cuatro rondas. Tú compruebas el sonido y el movimiento.

**Qué más incluye**

- **[Instrucciones para tu IA (en portugués)](skill/estilo-viral/SKILL.md)**: guía a Codex o a Claude Code en cada paso y le indica cuándo detenerse para esperar tu visto bueno.
- **[Playbook con pedidos listos para usar](PLAYBOOK.es.md)**: te guía desde una carpeta vacía hasta el video terminado, con textos para pegar en la IA y soluciones a errores comunes.
- **[Ejemplo completo](exemplo/)**: muestra un caso real con la comparación, las reglas, el plan, las imágenes, la voz y las evaluaciones de los revisores, que no se pusieron de acuerdo.
- **[Comparación a ciegas](kit/duelo.py)**: compara los fotogramas de tu video con los del video de referencia sin identificar de cuál vienen, en orden aleatorio, y señala la falla más importante.
- **[Revisión de tu computadora](kit/pronto.py)**: comprueba si tienes Python y FFmpeg (el programa que abre los videos), verifica que tu IA responda y te dice qué falta.

---

## Instalación técnica

**Necesitas:** Python 3.10+, FFmpeg (con `ffprobe`) y `codex` o `claude` en la terminal, con la sesión de tu suscripción ya iniciada (la aplicación por sí sola no basta). El `kit/` usa solo la biblioteca
estándar. El ejemplo (`exemplo/montar.py`) también usa Pillow. Se probó en Linux, con Python 3.12, el 23/12/2026.

Las salidas del kit están en portugués.

```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest        # pruebas con video sintético; la IA se simula y no consume cuota
python3 -m kit pronto      # verifica Python, FFmpeg y si tu IA responde (1 pregunta breve a cada una)
python3 -m kit --help
```

Skill en Claude Code: copia `skill/estilo-viral/` a `.claude/skills/` del proyecto. En Codex: a `~/.agents/skills/`.
Ejecuta los comandos desde la raíz de este repositorio.

## El proceso, de principio a fin

🧠 tú · ⚙️ programa · 🤖 Codex o Claude Code

| # | paso | comando | quién |
|---|---|---|---|
| 1 | Comparar los dos grupos (5 o más videos en cada uno) | `python3 -m kit comparar trabalho/refs` | 🧠⚙️ |
| 2 | Preparar la hoja de fotogramas y la ficha, y escribir y comprobar los porqués | `python3 -m kit ficha trabalho/refs/deram-certo/referencia.mp4 trabalho/ficha` → `python3 -m kit porques trabalho/ficha/referencia-porques.json`; con 2 fichas o más, `python3 -m kit repeticao trabalho/ficha/*-porques.json` | ⚙️🤖 |
| 3 | Escribir hasta 10 reglas y aprobarlas | `python3 -m kit regras regras.json` | 🤖🧠 |
| 4 | Convertir el guion en un plan, con una imagen por frase | `python3 -m kit plano roteiro.txt plano.json` → `python3 -m kit conferir-plano plano.json --regras regras.json` → `python3 -m kit pedidos plano.json` | 🤖🧠 |
| 5 | Probar los 3 primeros segundos (si quieres, antes puedes probar solo con una imagen fija: `abertura.png`) | `python3 -m kit gancho abertura.mp4 trabalho/gancho --assunto "Este vestido tiene un bolsillo oculto"` | 🤖 |
| 6 | Montar el video con tus fotos, videos y voz, medirlo según las reglas y pasarlo por los tres revisores | `python3 -m kit montar plano.json video.mp4 --vozes trabalho/voz` → `python3 -m kit testar regras.json video.mp4` → `python3 -m kit juri video.mp4 regras.json trabalho/juri` | 🤖⚙️ |
| 7 | Ver el video y comentar para reescribir la regla | `python3 -m kit nota regras.json R3 "<tu comentario>" "<regla nueva>" --reprovado video.mp4` | 🧠⚙️ |

Pon los videos que funcionaron en `trabalho/refs/deram-certo/` y los que fallaron en `trabalho/refs/falharam/`. Guarda tus grabaciones de voz en `trabalho/voz/`. El texto después de `--assunto` es un ejemplo: cámbialo por el tema de tu video.

Códigos de salida: `0` aprobado · `1` rechazado · `2` la IA no respondió (no cuenta como aprobación) · `3` se alcanzó el límite de 4 rondas.

- **¿Solo tienes una de las IA?** `pronto` detecta cuáles responden con tu suscripción y el kit hace todo con ellas en conversaciones separadas. Para elegir, usa `--leitor` en `gancho` y
  `--motores` en `juri` (orden: claridad, ritmo, estilo).
- **Montaje:** cada escena del plan indica un `arquivo` (foto o video), un `texto` para la pantalla y, si es un video, el `inicio`. Los archivos de voz son
  `1.wav`, `2.wav`… (o `.m4a`), uno por frase. Sin `--vozes`, obtienes una vista previa sin audio.
- **Genera contenido con la IA que prefieras.** En cada escena cuyo campo `origem` tenga el valor `gerar` (generar), elige `imagem` (imagen, la opción predeterminada) o `vídeo` (video) en `gerar_como`. `python3 -m kit pedidos plano.json` escribe en `pedidos.md`, en la carpeta del plan, un texto por escena que puedes pegar en cualquier generador. Genera el contenido donde prefieras, guarda los archivos en `geradas/`, en esa misma carpeta, con los nombres indicados y vuelve a ejecutar el comando. El kit agrega los archivos al plan. El kit no llama a ningún generador ni consume créditos de generación.
- **Lo que se repite es parte del estilo:** `repeticao` separa los momentos que aparecen en 2 videos o más de los que aparecen en uno solo.
- **Una regla que sí filtra:** con `--reprovado`, `nota` mide el video que rechazaste. Si el video cumple la regla nueva, la regla es demasiado permisiva y no se
  guarda. Hazla más estricta con `--min` y `--max`. En una regla que se comprueba a ojo, mira el video y confirma con `--barra` y la pregunta nueva en `--olho`.
- **Duelo a ciegas (extra):** `python3 -m kit duelo video.mp4 trabalho/refs/deram-certo/referencia.mp4 trabalho/duelo` muestra los dos videos sin nombre y en un orden
  elegido al azar. Un empate no cuenta como victoria y el resultado no se incluye en el recuento de los tres revisores.
- **Lo que los revisores no ven:** miran fotogramas fijos. El sonido y el movimiento figuran como “não conferidos” (sin verificar). Mira el video con el sonido activado.
- **Otra skill para la misma tarea (opcional).** En [terceiros/clone](terceiros/clone) encontrarás `clone`, tal como la distribuye su autor, Jack Roberts. Crea una pizarra con los momentos del video y ejecuta evaluaciones por separado. Está en inglés, requiere `numpy` y `Pillow`, y el kit funciona sin ella. Consulta el reconocimiento al autor y las precauciones en [terceiros/AVISO.md](terceiros/AVISO.md).
- **Cambiar el modelo:** `ESTILO_CODEX_MODELO` y `ESTILO_CLAUDE_MODELO`. Si no las defines, se usa el modelo predeterminado del programa.
- **Suscripción, no API:** el kit elimina las claves de API del entorno antes de llamar a `codex` y `claude`.
- `python3 -m kit medidas` enumera las 13 métricas que puede usar una regla.

## El ejemplo (medido el 23/12/2026)

- **Muestra:** 42 Shorts del canal INEMA FTD con 4 días o más publicados. Se compararon los 10 más vistos (59 a 1.006 visualizaciones) con los 10
  menos vistos (0 a 8). **Ninguna de las 13 métricas permitió distinguir los grupos** ([tabla](exemplo/comparacao.md)). Cambios de imagen por
  minuto: 9,7 en los más vistos y 12,9 en los menos vistos. La muestra es pequeña y proviene de un solo canal. Sirve para mostrar el método.
- **Estilo:** el del Short más visto de la muestra, en [11 fotogramas con su porqué](exemplo/porques.json) y [8 reglas](exemplo/regras.json).
- **Video nuevo con ese estilo:** [guion](exemplo/roteiro.txt), [plan](exemplo/plano.json) y [resultado](guia/assets/exemplo.mp4),
  montado mediante el script `exemplo/montar.py`, con imágenes de Codex y voz generada localmente.
- **3 primeros segundos:** Codex y Claude, en conversaciones nuevas, entendieron de qué trataba el video en las cuatro versiones ([respuestas](exemplo/revisao/)).
- **Tres revisores:** se llegó al límite de 4 rondas **sin unanimidad**. El revisor de ritmo (Claude) dijo que sí en todas. Los revisores de claridad y
  estilo (Codex) dijeron que no en todas, con calificaciones entre 6 y 7,5. Las críticas mejoraron el video (pantallas de celular vacías, demasiados números en
  pantalla, un ejemplo abstracto), pero al final una contradijo a otra: en la ronda 2 pidieron un número a la vez y en la 4 pidieron los dos juntos.
  Por eso existe el límite. A partir de ahí, decide una persona. La versión publicada es la de la 4.ª ronda ([votos](exemplo/revisao/))
- **Para rehacer el video:** `python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4`

## Qué cambió

- **1.2.0 (23 de diciembre de 2026).** `pedidos` escribe el texto para cada escena que quieras generar con cualquier generador de imágenes o video. El kit incluye la skill `clone` con reconocimiento a su autor. `juri`, `nota`, `gancho` y `repeticao` rechazan respuestas incompletas. `repeticao` requiere que cada ficha tenga un campo `id`. Las fichas de la versión 1.0 no tienen ese campo.
- **1.1.0 (23/12/2026):** la ficha incluye “cómo se mueve” y una prueba para ver qué pasa al quitar la imagen. Se incorporaron `repeticao`, `duelo` y `nota --reprovado`. `gancho` acepta una imagen fija, el revisor
  de estilo verifica regla por regla y el [PLAYBOOK](PLAYBOOK.es.md) incluye instrucciones listas para pegar en la IA en cada etapa. Las fichas y las reglas de la 1.0 siguen siendo válidas. El ejemplo es de la 1.0.
- **1.0.0 (23/12/2026):** primera versión.

## Kits que se complementan

[Estilo em Skill](https://github.com/inematds/estilo-em-skill/blob/main/README.es.md) (video ilustrado con un estilo fijo) ·
[Teste dos 3 Segundos](https://github.com/inematds/teste-3-segundos/blob/main/README.es.md) (¿alguien que no te conoce entiende tu portada, página o texto?) ·
[Editor de Reels](https://github.com/inematds/editor-de-reels/blob/main/README.es.md) (limpia y finaliza tu grabación) ·
[Claude edita seu vídeo](https://github.com/inematds/claude-edita-seu-video/blob/main/README.es.md) (edición de un video ya grabado).

Gratis en [INEMA.CLUB](https://inema.club). La licencia MIT se aplica al material de INEMA. El contenido de la carpeta `terceiros/` pertenece a otro autor (consulta el [aviso](terceiros/AVISO.md)).
