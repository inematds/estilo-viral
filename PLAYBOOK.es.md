# PLAYBOOK: de una carpeta vacía a tu video en el estilo que admiras

🇧🇷 [Português](PLAYBOOK.md) · 🇺🇸 [English](PLAYBOOK.en.md) · 🇪🇸 [Español](PLAYBOOK.es.md)

## 1. Lo que vas a construir

Un proceso que aprende el **porqué** de la edición de videos cortos y verifica tu video antes de publicarlo. Al final tendrás un
archivo de reglas que sirve para cualquier tema y un video que pasó por un lector externo y por tres revisores.

```
deram-certo/ + falharam/ ──► comparar ──► ficha de los porqués ──► reglas (hasta 10)
                                                                      │
roteiro.txt ──────────────► plan (1 imagen por frase) ◄────────────────┘
                                   │
                      apertura ──► prueba de los 3 segundos ──► montar ──► medir + 3 revisores ──► tú
                                   ▲                                          │ "no" (hasta 4 rondas)
                                   └──────────────────────────────────────────┘
```

## 2. Antes de empezar

| qué | cómo verificarlo |
|---|---|
| Python 3.10+ | `python3 --version` |
| FFmpeg | `ffmpeg -version` y `ffprobe -version` |
| `codex` y/o `claude` con sesión iniciada en tu cuenta de suscripción | `codex login status` · abrir `claude` |
| Pillow, solo para el ejemplo | `python3 -c "import PIL"` |

El kit es gratis y funciona sin API. La prueba de los 3 segundos hace 2 consultas a la IA y cada ronda de revisión hace 3, dentro del límite de
tu suscripción. Probado en Linux el 23/12/2026.

Las salidas del kit están en portugués.

## 3. Las carpetas

```
kit/pronto.py      verifica el equipo y qué herramientas de IA responden
kit/medir.py       video → 13 cifras (cambios de imagen, movimiento, brillo, silencio, volumen…)
kit/comparar.py    deram-certo × falharam, con "não separa" (no distingue) si no distingue los grupos
kit/quadros.py     hoja de fotogramas, ficha de los porqués y lo que se repite entre videos
kit/regras.py      hasta 10 reglas, cada una con su motivo y una forma de verificarla
kit/plano.py       guion → una imagen por frase y un texto para cada escena que quieras generar
kit/montar.py      plan + fotos, videos y voz → video vertical
kit/gancho.py      prueba de los 3 segundos
kit/juri.py        tres revisores, con un máximo de 4 rondas
kit/duelo.py       extra: tu video frente a la referencia, a ciegas
kit/comum.py       ffmpeg, JSON y consultas a la IA mediante la suscripción
skill/estilo-viral/SKILL.md   el paso a paso para Codex o Claude Code
terceiros/clone/   skill opcional de otro autor, con reconocimiento en terceiros/AVISO.md
exemplo/           el caso completo, con la comparación, los porqués, las reglas, el plan, los votos y el código de montaje
tests/             pruebas que no consumen cuota
trabalho/          tus videos (fuera de git)
```

## 4. Pasos

### Paso 0: descargar y probar ⚙️
```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest
```
La última línea debe ser `OK` (correcto).
```bash
python3 -m kit pronto
```
Debe aparecer `PRONTO: o kit vai usar …` (LISTO: el kit usará …). El kit le hace una pregunta breve a cada herramienta de IA instalada y registra cuáles responden. Si falta algo, te dice qué es.

### Paso 1: comparar 🧠⚙️
Coloca 5 o más videos del mismo tipo en cada carpeta. Un video dio resultado si su rendimiento supera el promedio de su propio canal.
`deram-certo` = videos que funcionaron. `falharam` = videos que fallaron.
```bash
mkdir -p trabalho/refs/deram-certo trabalho/refs/falharam
python3 -m kit comparar trabalho/refs
```
Deben aparecer la tabla y el archivo `trabalho/refs/comparacao.md`. Que todo diga «não separa» (no distingue) es un resultado válido. Eso nos pasó en nuestra prueba.

### Paso 2: el porqué 🤖
```bash
python3 -m kit ficha trabalho/refs/deram-certo/<video>.mp4 trabalho/ficha
```
Pega este pedido en la IA.
```
Abre la hoja trabalho/ficha/<video>-folha.jpg y completa trabalho/ficha/<video>-porques.json. En cada fotograma, di qué ves,
cómo se mueve (qué entra, por dónde y en cuánto tiempo; si solo viste fotogramas fijos, indícalo), por qué está ahí
(qué quiere saber quien mira el video y si ese momento plantea la pregunta, la deja abierta o la responde) y qué se pierde si
lo quitas. Si no se pierde nada, escribe exactamente "nada". En parte, usa uno de estos valores exactos: gancho (gancho), legenda (subtítulo), imagem de apoio (imagen de apoyo), gráfico (gráfico), transição (transición), som (sonido) o fecho (cierre). En momento, usa el mismo nombre para el mismo tipo de momento en todos los videos.
Evita expresiones como "llama la atención", "bonito" o "moderno". Ejecuta python3 -m kit porques en el archivo hasta obtener
APROVADO (APROBADO).
```
Ejecuta `python3 -m kit porques trabalho/ficha/<video>-porques.json` y verifica que aparezca `APROVADO` (APROBADO). Lo que quedó con «nada» se marca como adorno y queda fuera del plan.

Con las fichas de 2 videos o más, distingue los rasgos del estilo de los que solo aparecen en un video.
```bash
python3 -m kit repeticao trabalho/ficha/<video1>-porques.json trabalho/ficha/<video2>-porques.json
```
Debe aparecer `APROVADO: N momento(s) se repetem` (APROBADO: se repiten N momento(s)).

### Paso 3: las reglas 🤖🧠
Pega este pedido.
```
Con la comparación y las fichas, escribe trabalho/regras.json con el formato de exemplo/regras.json. Escribe un máximo de 10 reglas.
Incluye el porqué de cada una, de dónde salió y cómo verificarla. Describe una acción concreta en cada regla. Incluye al menos 3 con
una medida (python3 -m kit medidas). Comprueba si otra persona podría recrear el estilo con otro tema usando solo estas reglas.
Ejecuta python3 -m kit regras hasta obtener APROVADO (APROBADO) y espera mi aprobación.
```
Este es el formato de una regla.
```json
{"id": "R3", "regra": "Una idea, una imagen", "por_que": "si la imagen sigue igual cuando cambia la idea, la persona deja de mirar",
 "origem": "ficha de 6 a 14,5 s", "conferir": {"medida": "plano_medio_s", "min": 1.5, "max": 3.5}}
```
Ejecuta `python3 -m kit regras trabalho/regras.json` y verifica que aparezca `APROVADO` (APROBADO). El video de referencia también debe cumplir sus propias reglas.
`python3 -m kit testar trabalho/regras.json trabalho/refs/deram-certo/<video>.mp4`.

### Paso 4: el plan 🤖🧠
Escribe la narración en `trabalho/roteiro.txt` con frases cortas.
```bash
python3 -m kit plano trabalho/roteiro.txt trabalho/plano.json
```
Pega este pedido.
```
Completa trabalho/plano.json siguiendo trabalho/regras.json. Incluye una imagen diferente por frase, y pon en origem uno de estos valores exactos: gravar (grabar),
gerar (generar), código (crear con código) o pronto (archivo disponible). Indica cómo hacerla, por qué va ahí, qué regla cumple y cómo será la transición. Para "gravar" (grabar), indica dónde ponerse,
hacia dónde mirar y cuántos segundos debe durar la toma. Indica qué consumiría créditos de algún servicio. Espera mi aprobación
antes de generar algo.
```
Ejecuta `python3 -m kit conferir-plano trabalho/plano.json --regras trabalho/regras.json` y verifica que aparezca `APROVADO` (APROBADO).
Si alguna escena tiene el valor `gerar` (generar) en el campo `origem`, elige `imagem` (imagen, la opción predeterminada y más económica) o `vídeo` (video) en `gerar_como` y ejecuta este comando:
```bash
python3 -m kit pedidos trabalho/plano.json
```
El comando crea `trabalho/pedidos.md` con un texto por escena. Pega cada texto en el generador que uses. Si tu IA crea imágenes, puedes pedírselas ahí mismo. Revisa el precio antes de generar.
Guarda cada archivo en `trabalho/geradas/` con el nombre indicado y vuelve a ejecutar el comando.
Cuando todas las escenas generadas tengan su archivo en el plan, verás `APROVADO: todas as cenas geradas têm arquivo no plano` (APROBADO). Mientras falten archivos, el kit te dirá cuántos faltan. La primera vez es lo normal, no un error.

### Paso 5: la apertura 🤖
Empieza con una imagen fija, ya sea una foto o un dibujo de la primera pantalla. Si cuesta entenderla, cambia la idea antes del montaje.
```bash
python3 -m kit gancho trabalho/abertura.png trabalho/gancho-imagem --assunto "Este vestido tiene un bolsillo oculto"
```
`--assunto` es lo que tu video quiere decir, en una frase; cambia el ejemplo por el tuyo.

Luego prueba los 3 segundos.
Crea `trabalho/abertura.json` con las primeras escenas del plan, hasta completar 3 segundos. En cada una, `arquivo` es tu foto o video (la ruta desde `trabalho/`)
y `texto` es el titular.
```bash
python3 -m kit montar trabalho/abertura.json trabalho/abertura.mp4
python3 -m kit gancho trabalho/abertura.mp4 trabalho/gancho --assunto "Este vestido tiene un bolsillo oculto"
```
Debe aparecer `APROVADO: entendeu do que se trata` (APROBADO: entendió de qué se trata). El tema se le revela únicamente al juez, después de que
el lector responde. Si no tienes una IA a mano, el mismo comando sin `--assunto` prepara la imagen y la pregunta para que las pegues en una conversación nueva.

### Paso 6: montar y revisar 🧠🤖⚙️
Completa `arquivo` y `texto` en todas las escenas. Graba un audio por frase en `trabalho/voz/` (`1.wav`, `2.wav`… o `.m4a` del celular).
```bash
python3 -m kit montar trabalho/plano.json trabalho/video.mp4 --vozes trabalho/voz
python3 -m kit testar trabalho/regras.json trabalho/video.mp4
python3 -m kit juri trabalho/video.mp4 trabalho/regras.json trabalho/juri
```
Debe aparecer `APROVADO pelos três` (APROBADO por los tres). Si el video no pasa, la IA lo corrige y vuelve a ejecutar la revisión. Cada ronda
queda en `trabalho/juri/rodada-N.json`. Para un video nuevo, usa una carpeta nueva. Los revisores solo ven fotogramas. Mira el video con el sonido activado.

Como prueba extra, compara tu video con la referencia, sin nombres y en un orden al azar. La prueba queda fuera del veredicto de los tres revisores.
```bash
python3 -m kit duelo trabalho/video.mp4 trabalho/refs/deram-certo/<video>.mp4 trabalho/duelo
```
Debe aparecer `GANHOU` (GANÓ), `PERDEU` (PERDIÓ) o `EMPATE` (EMPATE, que no cuenta como victoria), junto con el mayor defecto y cómo corregirlo.

### Paso 7: tu comentario 🧠⚙️
Si la regla incluye una medida, ajusta el rango y demuestra que la nueva regla rechaza el video que descartaste.
```bash
python3 -m kit nota trabalho/regras.json R3 "pasó muy rápido" "Imágenes más calmadas: 2 s o más en promedio" --min 2 --reprovado trabalho/video.mp4
```
Si el video rechazado cumple la nueva regla, el kit la considera demasiado permisiva y descarta el cambio. Si la regla se verifica a simple vista, mira tú el video rechazado. Si la regla nueva lo rechaza, confirma con `--barra` y escribe la pregunta nueva en `--olho`:
```bash
python3 -m kit nota trabalho/regras.json R1 "no mostró el precio" "El precio aparece junto a la prenda" --olho "¿el precio está en pantalla, junto a la prenda?" --barra --reprovado trabalho/video.mp4
```

La respuesta debe indicar que la cantidad de reglas sigue siendo la misma. El antes y el después quedan en `historico`, en el mismo archivo.

## 5. Programación y seguimiento

El proceso se ejecuta a pedido y requiere tu aprobación en tres puntos. El historial queda en los archivos de `trabalho/`.

## 6. Cuando algo salga mal

| qué nos pasó | qué hacer |
|---|---|
| Un video con unos 10 cambios de imagen dio 0. La primera medición solo detectaba cortes directos. | La medición ya cuenta las disolvencias. Desconfía de las cifras que no coincidan con lo que ves. |
| Al corregir un defecto, se incumplió otra regla (la apertura empezó a cambiar de imagen demasiado seguido). | Ejecuta `testar` después de cada corrección, antes de llamar a los revisores. |
| Un revisor pidió una pantalla que ya estaba en el video. La hoja de fotogramas se la había saltado. | La hoja ya cubre esos tramos. Abre `rodada-N.jpg` y mira lo que vieron los revisores. |
| Los revisores se contradijeron (un número a la vez × los dos juntos). | Cuando la diferencia es de gustos, decide tú. |
| Al titular le faltó la última letra («NÃO PARA N»). El `drawtext` de ffmpeg 6.1 pierde una letra por acento. | El motor de subtítulos de ffmpeg ahora dibuja el texto. Mira siempre el video, incluso si el mensaje indica que todo salió bien. |
| `NÃO TESTADO` (NO PROBADO) o `INCOMPLETO` (INCOMPLETO) | La IA quedó sin responder (inicio de sesión, límite de uso). Esto no significa que el video esté aprobado: vuelve a ejecutar la prueba o cambia de motor. |
| `PARE: já foram 4 rodadas` (DETENTE: ya van 4 rondas) | Cambia el plan o las reglas y empieza en una carpeta nueva. |

### Precauciones para aplicar el método (situaciones previstas fuera de nuestra prueba)

| en qué fijarte | qué hacer |
|---|---|
| El video se ve bien, pero habla del tema equivocado. | Prueba la primera imagen con alguien que desconozca el tema antes del montaje. |
| El texto lo cuenta todo y las imágenes por sí solas dicen poco. | Tapa el texto y fíjate si las imágenes cuentan la historia por sí solas. |
| El mismo defecto vuelve en la siguiente ronda. | Cambia la manera de hacerlo, no el acabado. |
| El mismo gesto aparece dos veces. | Escribe la función de cada momento. Si cumplen la misma función, hay repetición. |
| Un número grande sin unidad. | Pon la unidad al lado, como en «9,7 cambios de imagen por minuto». |
| La pregunta revela la respuesta («¿El vaso parece real?»). | Pregunta «¿Qué es esto?» y usa un nombre de archivo neutro. |

## 7. Pedidos listos para copiar, uno por etapa

Reemplaza lo que está entre corchetes y pégalo en tu IA con la carpeta del kit abierta.

**Estudiar el estilo**
```
Sigue la skill en skill/estilo-viral/SKILL.md. Las respuestas del kit están en portugués. Tradúcemelas al español. Quiero aprender
un estilo de edición. Los videos que dieron resultado están en [carpeta] y los que fallaron, en [carpeta]. Espera mi aprobación
antes de montar. Compara los dos grupos, completa la ficha de [2 o más videos] con lo que se ve, cómo se mueve y por qué funciona,
y muestra qué se repite entre ellos. Quita los adornos. Al final, dame hasta 10 reglas, cada una con una forma de detectar su
incumplimiento a simple vista, y espera mi aprobación.
```
**Solo la apertura**
```
Por ahora, trabaja solo en la apertura. Mi video trata de [tema en una frase]. Con las reglas de [regras.json], crea primero una
imagen fija de la apertura que un niño de 10 años pueda entender y haz la prueba en una conversación nueva. Si la imagen no se
entiende, cambia la idea. Cuando pase la prueba, haz solo los primeros 3 segundos y vuelve a probar. Dime el precio de cualquier
recurso o servicio de pago antes de usarlo.
```
**Montar**
```
Usa este guion: [guion]. Usa una imagen diferente por frase siguiendo [regras.json]. Usa lo que grabé y reserva la generación para
lo que no se pueda grabar. Dime primero cuánto cuesta y espera mi aprobación. Empieza por la parte más difícil y deja las transiciones
para el final. Verifica las reglas y ejecuta la revisión con los tres revisores, hasta 4 rondas. Muéstrame qué dijo cada uno y qué
quedó por verificar.
```
**Guardar el estilo**
```
Me gustó este video. Deja en [regras.json] la lista más corta que permita recrear este estilo, de preferencia con 7 reglas o menos,
cada una con una forma de verificarla. Para el próximo video, lee ese archivo antes de empezar.
```
**Comentar después de cada video**
```
Quiero cambiar esto: [lo que me molestó]. Reescribe una sola regla en [regras.json] y demuestra que la nueva regla rechaza la versión
que no me gustó: [video.mp4].
```

## 8. Próximos pasos

- Para hacer gráficos animados, ve cómo `exemplo/montar.py` dibuja números, barras y tarjetas.
- Guarda un archivo de reglas por estilo y mezcla dos referencias para que el resultado sea tuyo.
- Usa las mismas preguntas para la portada y el título. ¿Por qué hizo clic la persona?
- Prueba otro programa de montaje. El plan sirve para cualquier editor.
