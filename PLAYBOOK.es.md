# PLAYBOOK: de una carpeta vacía a tu video en el estilo que admiras

🇧🇷 [Português](PLAYBOOK.md) · 🇺🇸 [English](PLAYBOOK.en.md) · 🇪🇸 [Español](PLAYBOOK.es.md)

## 1. Lo que vas a construir

Un proceso que aprende el **porqué** de las decisiones de edición en videos cortos y comprueba tu video antes de publicarlo. Al final tendrás un archivo de reglas que puedes aplicar a cualquier tema y un video que pasó por un lector externo y tres revisores.

```
deram-certo/ + falharam/ ──► comparar ──► ficha de los porqués ──► reglas (hasta 10)
                                                                         │
roteiro.txt ──────────────► plan (1 imagen por frase) ◄───────────────────┘
                                   │
                     apertura ──► prueba de los 3 segundos ──► montar ──► medir + 3 revisores ──► tú
                                   ▲                                       │ «no» (hasta 4 rondas)
                                   └───────────────────────────────────────┘
```

## 2. Antes de empezar

| qué necesitas | cómo comprobarlo |
|---|---|
| Python 3.10+ | `python3 --version` |
| FFmpeg | `ffmpeg -version` y `ffprobe -version` |
| `codex` y/o `claude` con la sesión de tu suscripción iniciada | `codex login status` · abrir `claude` |
| Pillow, solo para el ejemplo | `python3 -c "import PIL"` |

El kit es gratis y funciona sin API. La prueba de los 3 segundos hace 2 consultas a la IA y cada ronda de revisión hace 3, dentro del límite de tu suscripción. Probado en Linux el 23/12/2026. Las salidas del kit están en portugués.

## 3. Las carpetas

```
kit/pronto.py      comprueba el equipo y qué IA responden
kit/medir.py       video → 13 valores (cambios, movimiento, brillo, silencio, volumen…)
kit/comparar.py    compara deram-certo y falharam e indica «não separa» (no distingue los grupos) cuando corresponde
kit/quadros.py     hoja de fotogramas y ficha de los porqués
kit/regras.py      hasta 10 reglas, cada una con su porqué y cómo comprobarla
kit/plano.py       guion → una imagen por frase
kit/montar.py      plan + fotos, videos y voz → video vertical
kit/gancho.py      prueba de los 3 segundos
kit/juri.py        tres revisores, con un máximo de 4 rondas
kit/comum.py       ffmpeg, JSON y las consultas a la IA mediante la suscripción
skill/estilo-viral/SKILL.md   instrucciones paso a paso para Codex o Claude Code
exemplo/           el caso completo con comparación, porqués, reglas, plan, votos y código de montaje
tests/             pruebas que puedes ejecutar sin consumir tu cuota
trabalho/          tus videos (fuera de git)
```

## 4. Pasos

### Paso 1: descargar y probar ⚙️
```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest
```
La última línea debe decir `OK` (correcto).
```bash
python3 -m kit pronto
```
Debe aparecer `PRONTO: o kit vai usar …` (LISTO, el kit va a usar…). El kit hace una pregunta breve a cada IA instalada y registra cuáles responden. Si falta algo, te indica qué es.

### Paso 2: comparar 🧠⚙️
Coloca 5 o más videos del mismo tipo en cada carpeta. Un video que funcionó bien es aquel que superó el promedio de su propio canal.
```bash
mkdir -p trabalho/refs/deram-certo trabalho/refs/falharam
python3 -m kit comparar trabalho/refs
```
Deben aparecer la tabla y el archivo `trabalho/refs/comparacao.md`. Si todos los resultados dicen `não separa` (no distingue los grupos), la comparación sigue siendo válida. Eso fue lo que obtuvimos.

### Paso 3: el porqué 🤖
```bash
python3 -m kit ficha trabalho/refs/deram-certo/<video>.mp4 trabalho/ficha
```
Prompt para la IA
```
Abre la hoja trabalho/ficha/<video>-folha.jpg y completa trabalho/ficha/<video>-porques.json. Para cada fotograma, indica qué ves,
por qué está ahí (qué entiende o siente la persona que lo ve) y qué se pierde al quitarlo. Evita expresiones como «llama la atención»,
«bonito» o «moderno». Ejecuta python3 -m kit porques con el archivo hasta obtener APROVADO (APROBADO).
```
Ejecuta `python3 -m kit porques trabalho/ficha/<video>-porques.json` y comprueba que aparezca `APROVADO` (APROBADO).

### Paso 4: las reglas 🤖🧠
Prompt
```
Con la comparación y las fichas, escribe trabalho/regras.json en el formato de exemplo/regras.json. Incluye como máximo 10 reglas.
Para cada una, explica por qué existe, de dónde salió y cómo comprobarla. Incluye al menos 3 con una medición
(python3 -m kit medidas). Comprueba si otra persona podría recrear el estilo con otro tema usando solo estas reglas.
Ejecuta python3 -m kit regras hasta obtener APROVADO (APROBADO) y espera mi confirmación.
```
Formato de una regla
```json
{"id": "R3", "regra": "Una idea, una imagen", "por_que": "si la imagen sigue igual cuando cambia la idea, la persona deja de mirar",
 "origem": "ficha de 6 a 14,5 s", "conferir": {"medida": "plano_medio_s", "min": 1.5, "max": 3.5}}
```
Ejecuta `python3 -m kit regras trabalho/regras.json` y comprueba que aparezca `APROVADO` (APROBADO). El video de referencia también debe cumplir sus propias reglas. Compruébalo con `python3 -m kit testar trabalho/regras.json trabalho/refs/deram-certo/<video>.mp4`.

### Paso 5: el plan 🤖🧠
Escribe la narración en `trabalho/roteiro.txt` con frases cortas.
```bash
python3 -m kit plano trabalho/roteiro.txt trabalho/plano.json
```
Prompt
```
Completa trabalho/plano.json siguiendo trabalho/regras.json. Para cada frase, usa una imagen distinta y pon en origem uno de estos valores exactos:
gravar (grabar), gerar (generar), código (crear con código) o pronto (archivo disponible). Indica cómo prepararla, por qué va ahí, qué regla cumple y qué transición lleva.
Si hay que grabarla, indica dónde colocarse, hacia dónde mirar y cuántos segundos debe durar.
Indica qué consumiría créditos de algún servicio. Espera mi confirmación antes de generar cualquier material.
```
Ejecuta `python3 -m kit conferir-plano trabalho/plano.json --regras trabalho/regras.json` y comprueba que aparezca `APROVADO` (APROBADO).

### Paso 6: la apertura 🤖
Crea `trabalho/abertura.json` con la primera escena del plan. En esa escena, `arquivo` es tu foto o video (con la ruta relativa a `trabalho/`) y `texto` es el titular.
```bash
python3 -m kit montar trabalho/abertura.json trabalho/abertura.mp4
python3 -m kit gancho trabalho/abertura.mp4 trabalho/gancho --assunto "Este vestido tiene un bolsillo oculto"
```
`--assunto` es lo que tu video quiere decir, en una frase; cambia el ejemplo por el tuyo.
Debe aparecer `APROVADO: entendeu do que se trata` (APROBADO, entendió de qué se trata). El tema se le da únicamente al juez, después de que el lector responda. Si no tienes una IA disponible, el mismo comando sin `--assunto` prepara la imagen y la pregunta para que las pegues en una conversación nueva.

### Paso 7: montar y revisar 🧠🤖⚙️
Completa `arquivo` y `texto` en todas las escenas. Graba un audio por frase en `trabalho/voz/` (`1.wav`, `2.wav`…, o `.m4a` desde el celular).
```bash
python3 -m kit montar trabalho/plano.json trabalho/video.mp4 --vozes trabalho/voz
python3 -m kit testar trabalho/regras.json trabalho/video.mp4
python3 -m kit juri trabalho/video.mp4 trabalho/regras.json trabalho/juri
```
Debe aparecer `APROVADO pelos três` (APROBADO por los tres). Si el video no pasa, la IA lo corrige y repite la revisión. Cada ronda queda registrada en `trabalho/juri/rodada-N.json`. Usa una carpeta nueva para cada video nuevo.

### Paso 8: tu comentario 🧠⚙️
```bash
python3 -m kit nota trabalho/regras.json R3 "la pantalla del gráfico pasó muy rápido" "Una idea, una imagen; una pantalla con número dura 2 s o más"
```
Comprueba que la respuesta indique que la cantidad de reglas sigue siendo la misma. La versión anterior y la nueva quedan en `historico`, en el mismo archivo.

## 5. Programación y seguimiento

El proceso requiere tu confirmación en tres puntos y se ejecuta manualmente. El historial queda en los archivos de `trabalho/`.

## 6. Si algo sale mal

| lo que nos pasó | qué hacer |
|---|---|
| Un video con unos 10 cambios de imagen dio 0 porque la medición inicial solo detectaba cortes directos | la medición ya cuenta los fundidos. Revisa cualquier valor que no coincida con lo que ves |
| Al corregir un defecto se incumplió otra regla porque la apertura quedó con demasiados cambios de imagen | ejecuta `testar` después de cada corrección, antes de llamar a los revisores |
| Un revisor pidió una pantalla que ya estaba en el video porque la hoja de fotogramas se la había saltado | la hoja ya cubre todo el video. Abre `rodada-N.jpg` y mira lo que vieron los revisores |
| Los revisores se contradijeron (un número a la vez × los dos juntos) | cuando la diferencia es de gusto, decide tú |
| Al titular («NÃO PARA N») le faltó la última letra porque `drawtext` de ffmpeg 6.1 pierde una letra cuando hay una tilde | el motor de subtítulos de ffmpeg ya se encarga de dibujar el texto. Reproduce siempre el video, aunque aparezca un mensaje de éxito |
| `NÃO TESTADO` (SIN PROBAR) o `INCOMPLETO` (INCOMPLETO) | la IA se quedó sin responder. Revisa la sesión y el límite de uso, y vuelve a ejecutar el comando o cambia de motor para obtener un veredicto |
| `PARE: já foram 4 rodadas` (DETENTE, ya van 4 rondas) | cambia el plan o las reglas y empieza en una carpeta nueva |

## 7. Próximos pasos

- Para hacer gráficos animados, mira cómo `exemplo/montar.py` dibuja números, barras y tarjetas.
- Guarda un archivo de reglas por estilo y combina dos referencias para darle tu propio toque al resultado.
- Aplica la misma pregunta a la portada y al título. ¿Qué hizo que la persona hiciera clic?
- Prueba a montar el video en otro editor. Puedes usar el mismo plan en cualquiera.
