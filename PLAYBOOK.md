# Nordic Reign — playbook de vídeos

Este repositorio aloja los vídeos que se publican en Instagram y YouTube a través de Metricool, y el motor que los genera. Es la fuente de verdad para la tarea semanal.

## REGLAS VIGENTES (8 dic 2026, cambios del 11 y del 18 dic; aprobadas por Alfonso)

**Si algo de más abajo contradice esta sección, manda esta sección.** Lo de abajo es contexto e histórico (cómo se llegó a cada regla). Al cambiar una regla, cámbiala aquí con fecha y marca la antigua como sustituida.

**Calendario diario (Europe/Madrid). Nunca Facebook.**

| Hora | Qué | Redes | Notas |
| --- | --- | --- | --- |
| 16:00 | Vídeo principal del día | YouTube (publicación sola) | `type short`, título con `#shorts`, `videoCoverMilliseconds 400`, 5 hashtags |
| 18:00 | El mismo vídeo | Instagram REEL | `videoThumbnailUrl` (portada de `covers.py`), `firstCommentText`, 5 hashtags |
| 18:00 | El mismo vídeo | TikTok (publicación aparte) | `title`, portada, 10 hashtags (5 + 5 generales), sin primer comentario |
| 18:30 | Historia | Instagram STORY | `<fecha>_story.jpg`, sin texto |
| 21:00 | Short corto de mito (serie NORSE MYTHS u otro dato) | TikTok + YouTube (dos publicaciones) | No va a Instagram. `engine/short.py`. **Lunes (desde el 21 dic): la runa de la semana, solo en YouTube** (prueba, 11 dic). **Domingo (desde el 27 dic): HÁVAMÁL** (18 dic) |
| Jueves 12:00, **semanas alternas** (11 dic) | Clip de estribillo de una canción del álbum | Instagram REEL + TikTok | No va a YouTube. Último: 10 dic. El del 24 dic (Hall of Illusions) no se hizo: falta la canción entera. Siguiente: 7 ene, o antes si hay sesión con el ordenador de Alfonso. Medir también los clics al botón de la canción en el SmartLink |
| 1.er martes del mes 12:00 | Noticias vikingas del mes | Instagram, TikTok y YouTube | Siguiente: 5 ene |

**Serie del vídeo principal por día:**

| Día | Serie | Fuente / regla |
| --- | --- | --- |
| Martes | SHOW vs SAGAS | Banco de temas abajo. Siguiente: 12 ene (29 dic: Heimdall en God of War; 5 ene: el martillo de Marvel) |
| Miércoles, sábado y domingo (tres por semana desde el 23 dic) | THE NORSE SAGA · EP. n | Tabla de episodios. Siguiente: Ep. 20 (miér. 6 ene), ya anunciado como «the world comes back». Desde el Ep. 17 la saga vuelve a las tres redes (los Ep. 14, 15 y 16 salieron solo en Instagram) |
| Jueves | WORDS FROM THE NORTH | |
| Viernes | REAL VIKINGS / MYTH vs HISTORY, alternos | 1 ene fue MYTH vs HISTORY → 8 ene REAL VIKINGS |
| — | HÁVAMÁL (short del domingo a las 21:00 desde el 27 dic) | Solo Bellows (1923) |
| Lunes | Dato suelto (WORDS, REAL VIKINGS o MYTH vs HISTORY) (desde el 21 dic) | Las runas pasan al short de las 21:00 solo en YouTube. Siguiente runa: Naudiz (10/24), lunes 11 ene |

**TikTok, 21:00: versión corta (prueba del 24 dic al 10 ene, aprobada por Alfonso el 22 dic):**
- Solo el TikTok de las 21:00. YouTube mantiene su versión de siempre y el TikTok de las 18:00 no cambia: es la referencia.
- 10–14 s, una sola idea en 3–4 frases, con el desenlace ya en el gancho; apertura B; sin fundido a negro, el final enlaza con el fotograma 0.
- Motor: `engine/tiktok_short.py` (añadir el guion corto y su `open_b` en `CUTS`). Archivo: `shorts/<fecha>_short_<nombre>_tk12.mp4`. Control: `qc.py … --max 14`.
- Se decide el 10 ene con TikTok Studio: se queda si supera el 45 % a los 3 s o el 15 % visto entero, o si algún vídeo pasa de 500 visualizaciones. Referencia (12 vídeos leídos el 22 dic): 15–39 % a los 3 s, 1–8 % visto entero, 211–268 visualizaciones. Si no llega, el siguiente cambio es el estilo visual.

**Cómo es cada vídeo (todas las series):**
- Motor: `engine/short.py` (9:16, voz Kokoro `am_michael`, subtítulos palabra a palabra). Todo lo que se lee en pantalla lo dice la voz. Escena solo de texto: centrada en vertical.
- Duración: máximo 30 s fuera de la saga; saga, menos de 60 s.
- **Títulos de YouTube de la saga (prueba desde el 12 dic):** el gancho primero y el número al final: «Why the Gods Feared Fenrir | The Norse Saga Ep. 11 #shorts». Comparar con los episodios anteriores (mediana 88 vistas en YouTube).
- **Seguimiento de la apertura B en la saga** (Ep. 11, 12 y 13): a las 48 h, salto a 3 s y porcentaje medio visto en Instagram frente al Ep. 10 (1.281 vistas, 43 % de salto) y la mediana anterior (~140 vistas). El Ep. 10 es una pista, no una prueba.
- **REAL VIKINGS y MYTH vs HISTORY (11 dic):** sello de lugar y año en pantalla en la escena del dato clave (p. ej. «L'ANSE AUX MEADOWS · 1021»), y cierre que pide votar el siguiente tema («Comment which Viking comes next»); el más votado entra en el banco con prioridad.
- **Apertura B (regla desde el 8 dic):** imagen fuerte y la frase gancho visibles en el fotograma 0. La cara o el objeto clave no puede quedar bajo la franja del texto: si el recorte lo tapa, usar una versión `images/<cuadro>_tall.jpg` (cuadro con franja superior difuminada) y poner la cara hacia el 45 % de la altura.
- Imágenes: solo cuadros y grabados de dominio público. Sin desnudos en ningún gancho ni en nada que vaya a Instagram. Vídeo de archivo: solo CC0, dominio público o CC BY (no SA), tomas firmes, crédito en el texto.
- Cierre: una pregunta de opinión o identidad (`end_text`), dicha en voz. La saga, sin cierre de tatuaje; su texto dice «The Norse Saga, episode n. Start from the prologue on the profile.»
- **Saga desde el 23 dic (18 dic):** antes del segundo 10 se anuncia el episodio siguiente; tras la pregunta, cierre dicho y en pantalla «Follow the saga. Episode N, <día>»; primer comentario de Instagram con elección entre dos cosas («Thor or the serpent? Pick one»).
- Etiqueta de IA en las tres redes en todo lo que lleve voz o música hecha con Suno (`isAiGenerated`, `isAiGeneratedContent`, `isAigc`). Las historias, no.
- Texto de la publicación: gancho, cuerpo, pregunta, fuente primaria, «Art: …», «Soundtrack: <canción> by Nordic Reign.», hashtags. Nunca «we/our/us». Sin rastro de IA (ver «marketingskills», punto 5). No suavizar las fuentes.
- **Control de calidad antes de programar:** `python3 engine/qc.py <vídeos…>` y mirar la hoja de fotogramas que genera. Es un aviso, no un bloqueo: un plano oscuro o una pausa intencionados valen.

**Suspendido (no producir hasta que Alfonso diga otra cosa):**
- Carruseles (desde el 21 nov; los que se publicaron no funcionaron: 9–32 vistas). Las menciones a «2 carruseles por semana» más abajo están sustituidas.
- Reel de Instagram con audio oficial y aviso al móvil (desde el 24 nov).
- Nombres en runas como serie fija (sustituida el 8 dic por SHOW vs SAGAS; solo si alguien pide su nombre).
- Reels de prueba de Instagram (A/B formal): hasta 200 seguidores en Instagram. Mientras, solo se comparan cambios grandes (más de 10 puntos en la tasa de salto), con la misma serie de la semana anterior.
- Tatuajes de nudos matemáticos (retirados el 1 dic).

**Rutina de la tarea del domingo:** 1) leer el documento de Hugin; 2) métricas (`metrics/AAAA-MM-DD.md`); 3) `getScheduledPosts` y producir solo los días que falten hasta 7 días por delante, siguiendo estas tablas; 4) `qc.py`; 5) programar y verificar; 6) añadir a las listas de YouTube los Shorts de la semana (Studio → Contenido → Shorts → marcar → «Add to playlist»); 7) ESTADO.md, documento del proyecto y relevo a Hugin.

## Estilo «cine» (22 dic; Alfonso lo aprueba para los Ep. 14, 15 y 16 de la saga, solo Instagram)

Para el resto de vídeos sigue `short.py` hasta que Alfonso decida con los datos de esos tres.

Motor `engine/cine.py`; guiones `engine/cine_ep14.py`, `cine_ep15.py` y `cine_ep16.py` (misma voz que en `short.py`; vídeos programados: `2026-12/*_ig_cine2.mp4`). Cuadro a pantalla completa con su color original, varios planos por frase cortados en la palabra, cámara que viaja a lo que se nombra, agua, barco y telas en movimiento, subtítulos grandes por grupos y efectos de sonido sintetizados. No es el efecto 3D descartado el 21 nov.
- Uso: `NR_ASR=<modelo Parakeet>/ python3 cine_ep15.py stills hoja.jpg` (hoja de planos, segundos) y `python3 cine_ep15.py <salida.mp4>` (unos 70 s con 4 núcleos).
- **Cierre y frase para compartir (22 dic, aprobado por Alfonso para los Ep. 14, 15 y 16):** el cierre adelanta lo que pasa en el siguiente episodio y da un motivo para seguir («On Saturday, mistletoe kills a god. Follow to see how»), en lugar de «Follow the saga. Episode N, <día>». Una sola petición en el vídeo. Cada episodio lleva una frase que apetezca enviar (14: la piedra de Altuna; 15: el muérdago de los besos; 16: «Who would hold the bowl for you?»). La elección entre dos cosas sigue en el primer comentario. Medir: seguidores, compartidos y comentarios por visualización.
- Cada episodio necesita sus planos (`shots`) escritos mirando los cuadros: coordenadas en píxeles del cuadro. Modelo para copiar: `cine_ep16.py`.
- Comprobar siempre la voz con el reconocimiento automático sobre la mezcla final: en la primera versión los efectos la tapaban.
- Al usar cuadros nuevos, añadir el autor a los créditos del texto.
- Medir a las 48 h y a los 7 días en Instagram: tasa de salto y tiempo medio visto, frente a los Ep. 10–13 (31,9–43,2 % y 12–17 s). El Ep. 11 tuvo promoción pagada: no usar sus visualizaciones como referencia. El texto, la voz, la música, la portada y la hora no cambian, para que la comparación sea del estilo.

## Coordinación con Hugin (desde el 4 dic)

Alfonso trabaja también con Hugin (ChatGPT). El documento compartido es «Nordic Reign | Hugin y Claude» (Google Doc `1aaYwT1OTMe6eynehNDDKjIoYLDgiLHFLJEDXvvwr3kk`). Al empezar cada sesión, leerlo con Google Docs y ver si hay relevos nuevos de Hugin. Al terminar, añadir al final un relevo con fecha: qué se ha hecho, qué queda y qué se necesita de Hugin. Sin borrar ni reescribir el texto de Hugin.

**Cuentas de Google (5 dic):** usar solo alfonsogervas@gmail.com. El conector de Google Docs está en esa cuenta; el de Google Drive estaba en alfonso@airlingo.io (lleno, y Airlingo ya no sigue): no usarlo hasta que Alfonso lo reconecte con su Gmail.

## Idea central

La cuenta cuenta una historia, no curiosidades sueltas. La columna es **The Norse Saga**: la mitología nórdica en orden, del vacío inicial al Ragnarök, en episodios numerados (miércoles y sábado). El resto de series de la semana gira alrededor del episodio en curso siempre que se pueda. Quien entra en el perfil debe poder seguir la historia y reconocer cada serie de un vistazo.

## Cuentas

- Marca Metricool: `nordicreignofficial`, blogId `7741806`, zona horaria `Europe/Madrid`.
- Redes enlazadas: Instagram (Reel), YouTube (Short) y TikTok (cuenta "Nordic Reign", enlazada el 4 nov). Cada vídeo se publica en las tres.
- Usuario en los vídeos: `@nordicreignofficial`.
- Publicación: ver el calendario de Reglas vigentes. Histórico de la prueba de horas (desde el 16 nov):
  - **YouTube Shorts: 16:00**, en una publicación aparte solo con YouTube (mismo vídeo, texto y `youtubeData`).
  - **Instagram + TikTok: 18:00**, en otra publicación con esas dos redes.
  - **Carruseles y extras: 12:00 entre semana, 10:00 en fin de semana.** Si un extra lleva YouTube, va en la misma publicación.
  - Por qué: `getBestTimeToPostByNetwork` (10 nov) da en TikTok el pico de tarde a las 18 h (un 30 % más que las 19 h, todos los días) y en mediodía a las 12 h (las 13 h caen en un bajón); en fin de semana el pico es a las 10 h. En YouTube, el pico es a las 16 h todos los días (las 19 h tienen un 40 % menos). En Instagram aún no hay datos. Parecen datos generales de la plataforma, no de nuestro público, así que se mide.
  - Línea base: 11–15 nov a las 19:00 con las tres redes juntas. Cada domingo, en el informe de métricas, comparar visualizaciones a 48 h por plataforma antes y después del cambio, y volver a pedir `getBestTimeToPostByNetwork` de las tres redes para la semana que se va a producir. Si Instagram empieza a dar datos y su mejor hora se separa 2 h o más de la de TikTok, publicar Instagram aparte también. Tras 3 semanas (domingo 6 dic), fijar las horas que ganen y anotarlas aquí.

## Cambios del 21 nov (Alfonso: «tira con todo»)
- **Gancho nuevo en todos los vídeos** (`engine/hook.py`): los 2 primeros segundos son un primer plano a pantalla completa del cuadro (cara, ojo, arma o la runa), en movimiento desde el fotograma 0, con la frase gancho en grande; luego sigue el vídeo normal con su audio. Uso: `python3 hook.py <vídeo> <salida> <imagen> x0,y0,x1,y1 "<línea blanca>|<línea dorada>"` (recorte en píxeles del cuadro ORIGINAL; para runas, un fotograma del propio vídeo). Nada de desnudos en el primer plano. La etiqueta de serie entra en el segundo 2. Aplicado ya del 22 al 30 nov (`*_hA.mp4`).
- **Reels de prueba de Instagram: EN PAUSA hasta tener 200 seguidores en IG** (requisito de Instagram; con menos, la publicación falla). Los de 22–30 nov fallaron o quedaron en borrador. Mientras tanto, el A/B del gancho se mide comparando cada vídeo con el de la misma serie de la semana anterior (vistas, salto a 3 s, tiempo medio). Al llegar a 200: variante B como `TRIAL_REEL` a las 21:00 (`*_hB.mp4`).
- **Mezcla de series desde el 8 dic:** 2–3 «Words from the North» por semana (la mejor serie) y menos nombres en runas (la peor). Lo concreta la producción del 6 dic.
- **Carruseles:** no se producen más; se publican los ya programados (hasta el 4 dic).
- **Duración:** fuera de la saga, máximo 30 s, con final que enlace con el principio.
- **Correcciones:** NO se hacen vídeos de corrección (Alfonso, 21 nov: con tan pocos comentarios queda mal destacarlo). Si alguien señala un error con fuente, Alfonso le responde y se corrige en la regla de rigor para lo siguiente. El vídeo hecho (`engine/v34_correction.py`) queda en borrador en Metricool, sin publicar.
- **Composición:** cuando una escena es solo texto, el bloque de texto va centrado en vertical; nada de texto arriba con media pantalla vacía.

## Prueba del segundo vídeo diario (26 nov: Alfonso lo pide para la semana del 30 nov)
- **1 dic: Alfonso da el OK a los 7 Shorts.** Activados (ya no son borradores) del 1 al 6 dic a las 21:00 en TikTok y YouTube; el de la ardilla (Ep. 3), que no salió el 30 nov, pasa al lunes 7 dic a las 21:00. La prueba se mide el domingo 6 dic con 6 vídeos.
- **27 nov: los cortes de `teaser.py` quedan DESCARTADOS** (Alfonso: la imagen no iba con lo que decía la voz, el águila sobre las raíces, y había texto en pantalla que la voz no terminaba de leer). Se rehacen como piezas propias con `engine/short.py` (`python3 short.py <nombre> <out.mp4> [stills]`, guiones en `SHORTS`), con tres reglas: (1) todo lo que se lee en pantalla lo dice la voz y viceversa (subtítulos palabra a palabra, comprobado: todas las tarjetas se iluminan enteras); (2) cada frase tiene su propia imagen, elegida para que enseñe lo que dice; (3) acaba en frases completas y en «Full episode on the profile.» dicho en voz. Créditos y fuentes solo en el texto de la publicación. Archivos en `2026-12/shorts/`. Temas: ardilla (Ep. 3), ojo de Odín (Ep. 7), Odín ahorcado (Ep. 6), cuervos (Ep. 7), Gleipnir (Prólogo), cabeza de Mímir (Ep. 5), Sleipnir (Ep. 9). Las 14 publicaciones quedan en BORRADOR hasta que Alfonso dé el OK.
- Del 30 nov al 6 dic, un **segundo vídeo diario a las 21:00 solo en TikTok y YouTube Shorts** (Instagram sigue con 1 al día). Son cortes de 13–21 s de un solo dato de la saga (`engine/teaser.py`: tramo del episodio ya renderizado con subtítulos y mezcla nueva, gancho de `hook.py` en los 2 primeros segundos y «Full episode on the profile» en los 2 últimos). Archivos en `2026-12/teasers/`.
- Por qué: Buffer (11,4 M de vídeos de TikTok) ve que las vistas medianas por vídeo apenas cambian con la frecuencia (~500) y que sube el techo (p90), así que más vídeos buenos = más vistas totales. Tres o cuatro al día se descartó por la revisión de Alfonso, el rigor y el material disponible.
- **Cómo se decide (domingo 6 dic):** vistas por vídeo de TikTok y YouTube de los cortes frente a los vídeos principales de la misma semana y frente a la mediana de las dos semanas anteriores. Si los cortes aguantan ≥ 80 % de la mediana y los principales no caen más de un 10 %, seguir con 2 al día y probar 3 en TikTok; si no, volver a 1.
- Cuidado: los cuadros con desnudos (Abildgaard, Frølich Ymir y Ask y Embla, el Odín de Frølich en la guerra de los Vanir) no van en ganchos; los Ep. 1, 2 y 4 se dejaron fuera de esta tanda por eso.

## Cambios del 25 nov (tarde)
- **Volumen voz/música:** en el Ep. 6 la música tapaba la narración (en los silencios quedaba solo 1,7 dB por debajo de la voz). `narrate.py` ahora pone la música a 0,18 (antes 0,45), le quita 6 dB entre 1 y 4 kHz (la banda de la voz) y la baja más fuerte mientras se habla: la diferencia sube a 6 dB y el reconocimiento automático de la narración pasa del 89 % al 94 %. Lo aplica solo `render_voiced`; para un vídeo ya renderizado, `narrate.remix(...)` cambia solo el audio (mantiene imagen, gancho y subtítulos). Remezclados el 25 nov los vídeos con voz del 28 nov al 6 dic (`*_mix.mp4`).

## Cambios del 24 nov (análisis de competidores, `metrics/competidores-2026-11-24.md`; Alfonso aprobó los puntos 1–4)
- **Subtítulos palabra a palabra en todo vídeo con voz** (saga y Hávamál): las tarjetas narradas se iluminan palabra a palabra cuando la voz las dice (la palabra que suena, en dorado; las que faltan, al 30 %). Basta con pasar `cards=cards` a `narrate.render_voiced(...)`; los tiempos salen del modelo Parakeet (`/home/claude/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8`, ruta en `NR_ASR`) sobre cada frase de Kokoro, y las palabras que no casan (nombres escritos fonéticamente, números) se interpolan. Las tarjetas no narradas (créditos, fuente, nórdico antiguo) se quedan como siempre. Ya está puesto en todos los scripts con voz. Ejemplo: `out/v25v_havamal47.mp4`.
- **TikTok, 10 hashtags; Instagram y YouTube, 5.** Como Metricool comparte el texto entre redes, TikTok va en una publicación **aparte** a la misma hora (mismo vídeo y portada, `tiktokData` igual, sin primer comentario) con los 5 hashtags de siempre + 5 generales: mitología/saga/runas/Hávamál/palabras → `#fyp #mythologytok #mythology #learnontiktok #vikingtok`; historia → `#fyp #historytok #learnontiktok #archaeology #vikingtok` (o `#mythology` si no es arqueología); tatuajes → `#fyp #tattootok #tattooideas #mythology #vikingtok`. Sin repetir los que ya estén. Aplicado ya a todo lo programado del 25 nov al 7 dic.
- **Serie nueva «SHOW vs SAGAS»** (etiqueta `nr.Label("SHOW vs SAGAS")`), una por semana desde el **martes 8 dic**, en el hueco de los nombres en runas (la serie que peor funciona; los nombres pasan a ser ocasionales, cuando alguien pida el suyo). Qué cuenta una serie, juego o película famosa frente a lo que dicen las fuentes. Reglas:
  - El gancho nombra la obra («Vikings got Lagertha from one book», «God of War got Mímir right»): la cultura pop es la puerta (los reels más vistos de thevikingchronicles son de la serie Vikings).
  - **Nunca fotogramas, capturas ni logos** de la serie o el juego: solo cuadros de dominio público, como siempre. El nombre de la obra va en texto.
  - Sin burla: la serie adapta, no «se equivoca». Formato «lo que sale en X / lo que dice la fuente», y si la serie acierta, decirlo (también engancha).
  - Máximo 30 s, con música del álbum y fuente en pantalla y en el texto; la regla de rigor manda (comprobar cada dato en la fuente antes de producir).
  - Hashtags IG: `#vikings #norsemythology` + 3 de la obra (`#vikingsseries #ragnarlothbrok`, `#godofwar #kratos`, `#thor #marvel`...).
- **Clip musical semanal (25 nov: Alfonso elige historia + vídeo real):** 20–25 s. Tres líneas de la historia de la canción sobre vídeo real de tormenta, mar o paisaje (gancho de 0 s), y cuando entra el estribillo, la letra palabra a palabra (tiempos de `engine/lyrics/<slug>.json`; el fragmento de `audio/` empieza donde dice la tabla de Música). Script modelo: `engine/chorus_bride.py` (The Bride in Thunder). El vídeo de fondo sigue hasta el final y el cierre (título de la canción) aparece encima; nada de fundido a fondo liso. Solo tomas firmes (trípode, slider o timelapse) y de 4K si se puede: a Alfonso le mareó y le pareció borroso el mar grabado a mano aunque estuviera estabilizado. Comprobar también que la toma no tenga cortes o saltos de cámara dentro (el timelapse de Colorado salta a los 15–16 s). Buena fuente: «LOFOTEN ISLANDS - NORWAY - 4K FILM» (Danny Rest, CC BY 3.0, 253 s de tomas nórdicas en 4K). Vídeo: Wikimedia Commons, solo CC0, dominio público o CC BY; los CC BY se citan en el texto (autor, licencia, Wikimedia Commons). Desde el contenedor Wikimedia da 429: se descarga con la terminal del ordenador de Alfonso a `C:\Nordic Reign\stock\` y se sube con `device_stage_files`. Nunca en el repositorio. **Aprobado el 25 nov: un clip cada jueves a las 12:00 (Instagram REEL y TikTok, publicaciones separadas; YouTube no), con el estribillo de cada canción del álbum.** Primero: The Bride in Thunder, 26 nov (`2026-11/2026-11-26_chorus_bride-in-thunder.mp4`).
  - **Regla de Alfonso: el vídeo tiene que tener relación con lo que se canta** (si la letra habla de fuego y hierro, fragua; si de cadenas bajo la montaña, cueva y roca). Elegir las tomas leyendo la letra del estribillo, no solo el tema del episodio.
  - Texto: gancho con la historia, 3–4 frases del mito con su fuente, «<canción>, by Nordic Reign. Full song: link in bio.», pregunta, créditos de vídeo (CC BY) y 5 hashtags (10 en TikTok). Primer comentario IG: «🎧 <canción>, from the album Before the End Begins. Link in bio.» `isAiGenerated`/`isAigc` = true (música hecha con Suno, como en los vídeos con letra de YouTube). Portada: `videoCoverMilliseconds: 400` (el gancho).
  - Si el estribillo cae fuera del fragmento de 75 s de `audio/`, usar la canción entera de `C:\Nordic Reign\mp3\` (subida con `device_stage_files`, nunca al repositorio; el clip de 20–25 s sí se sube). Producción: la sesión del domingo de la semana anterior, con el ordenador de Alfonso enlazado; si no lo está, se produce en la siguiente sesión con él y se le enseña antes de programar.
  - Plan (cada canción, el jueves de la semana de su episodio):
    | Jueves | Canción | Estribillo | Vídeo que encaja con la letra |
    | --- | --- | --- | --- |
    | 3 dic | Inside the Lie (Ep. 9, Loki) | «You feel it — don't you lie… I'm the voice you keep inside» | humo, niebla, llama de vela en la oscuridad, sombras |
    | 10 dic | Born in the Dark (Ep. 10–11, hijos de Loki) | «You can feel it — something's wrong / growing strong / What is made can't be undone» | lobos, bosque oscuro con niebla, noche |
    | 17 dic | Forge of Svartalfheim (Ep. 12, enanos) | «Strike again — feel the flame / Hold the line» | herrero forjando, chispas, metal fundido |
    | 24 dic | Hall of Illusions (Ep. 14, Útgarða-Loki) | «Nothing here was what it seemed… Fire, ocean, endless chains» | fuego, mar, niebla sobre montañas |
    | 31 dic | Thunder of the Gods (Ep. 15, Thor) | «Feel the storm — hear it roar / Break their lines» | tormenta y rayos (tomas distintas de las del 26 nov) |
    | 7 ene | Chains Beneath the Mountain (Ep. 18, Loki atado) | «Deep below the weight of stone» | cueva, roca, agua que gotea, montaña |
    | 14 ene | Nine Days Below (Ep. 6, Odín en el árbol) | (comprobar letra) | árbol enorme al viento, cielo nocturno, aurora |
    | 21 ene | Odin's Sacrifice (Ep. 7, el ojo y los cuervos) | (comprobar letra) | pozo o manantial, cuervos |
- **Colaboraciones** (punto 5): no aprobado por ahora.

## Series y semana tipo (de martes a lunes)

| Día | Serie (etiqueta `nr.Label`) | Contenido |
| --- | --- | --- |
| Martes | `YOUR NAME IN RUNES` → desde el 8 dic `SHOW vs SAGAS` | Hasta el 1 dic: nombres de `names.txt`. Desde el 8 dic: una serie, juego o película frente a las fuentes (banco de temas abajo); los nombres, solo de vez en cuando |
| Miércoles | `THE NORSE SAGA` · `EP. n` | Siguiente episodio de la lista |
| Jueves | `WORDS FROM THE NORTH` | Palabras/etimología, a ser posible del episodio de la semana |
| Viernes | `MYTH vs HISTORY` / `REAL VIKINGS` (alternos) | Semanas alternas (desde el 10 nov, competidores): **REAL VIKINGS** = la historia de una persona o tumba concreta con su fuente arqueológica o escrita (empieza el viernes 27 nov); **MYTH vs HISTORY** = qué dicen las fuentes o la arqueología sobre un mito (vuelve el 4 dic). |
| Sábado | `THE NORSE SAGA` · `EP. n` | Siguiente episodio |
| Domingo | `HÁVAMÁL` | Una estrofa del Hávamál (Bellows, 1923) o un kenning |
| Lunes | `RUNE` · `n / 24` | Siguiente runa del Futhark |

**[SUSPENDIDO, ver Reglas vigentes] Carruseles (desde el 13 nov, 2 por semana, Instagram + TikTok, 12:00 entre semana / 10:00 en fin de semana, sin YouTube):**
- **Miércoles · Myth vs History**: 5 mitos o datos de una lista con su fuente (`python3 carousel.py myths` como ejemplo; añade una función nueva por tema). Temas usados: «5 things Vikings never did», «Were Vikings tattooed?» (`python3 carousel.py tattooed`), «Vikings in America» (`python3 carousel.py vinland`), «Viking graffiti» (`NR_MONTH=2026-12 python3 carousel.py graffiti`). La carpeta de salida se elige con `NR_MONTH`. Textos de tatuaje ya preparados en `TATTOO` para los Ep. 2–7, y los carruseles de los Ep. 6 y 7 ya generados en `2026-11/carousels/` (solo hay que programarlos).
- **Viernes · El tatuaje del capítulo**: el del episodio publicado esa semana (`python3 carousel.py tattoo <slug>`; añade su entrada en `TATTOO` con gancho y cita de la fuente, solo Bellows 1923 o Prose Edda). Genera antes el diseño (ver Tatuajes). La plantilla va en baja resolución y con marca de agua: el tamaño completo es el producto de pago.
- Imágenes en `AAAA-MM/carousels/`, URL pública raw de GitHub. En Metricool: `instagramData.type = POST`, `tiktokData.autoAddMusic = true` y `title`. Máx. 5 hashtags.

**Música en las series sin voz** (nombres, palabras, mito vs. historia, runas): llevan una canción de `audio/` de fondo (aquí la voz cantada sí vale) y en el texto "Soundtrack: <canción> by Nordic Reign." antes de los hashtags. Elige la que encaje con el tema (enanos → Forge of Svartalfheim; Týr/Fenrir → Born in the Dark) y no repitas canción en días seguidos. Normaliza el audio a −14 LUFS.

Cada vídeo lleva su etiqueta de serie arriba durante todo el vídeo. Cada episodio de la saga termina con "Episode n+1: <día>  ·  @nordicreignofficial", y su texto de publicación dice "The Norse Saga, episode n. Start from the prologue on the profile."

## Episodios de The Norse Saga

Fuente principal: Snorri Sturluson, Prose Edda (Gylfaginning, Skáldskaparmál) y Poetic Edda (Völuspá, Hávamál, Þrymskviða, Lokasenna, Baldrs draumar). Cuando un episodio tiene canción, usarla como banda sonora si existe en `audio/` (ver Música).

| Ep. | Tema | Canción | Estado |
| --- | --- | --- | --- |
| Prólogo | Gleipnir: la cadena imposible y Fenrir | Born in the Dark | ✔ 2026-11-04 |
| 1 | Ginnungagap, Ymir, Auðumbla, Búri → Odín | — | ✔ 2026-11-07 |
| 2 | Odín, Vili y Vé matan a Ymir y hacen el mundo con su cuerpo | — | ✔ 2026-11-11 |
| 3 | Yggdrasil y los nueve mundos | — | ✔ 2026-11-14 |
| 4 | Ask y Embla, los primeros humanos | — | ✔ 2026-11-18 |
| 5 | La guerra entre Æsir y Vanir | — | ✔ 2026-11-21 |
| 6 | Odín, nueve noches colgado de Yggdrasil: el origen de las runas | Nine Days Below | ✔ 2026-11-25 |
| 7 | Odín entrega su ojo en el pozo de Mímir (y los cuervos Huginn y Muninn) | Odin's Sacrifice | ✔ 2026-11-28 |
| 8 | Kvasir y el hidromiel de la poesía | — | ✔ 2026-12-02 |
| 9 | La muralla de Asgard y el nacimiento de Sleipnir | Inside the Lie | ✔ 2026-12-05 |
| 10 | Los hijos de Loki: Fenrir, Hel, Jörmungandr | Born in the Dark | ✔ 2026-12-09 |
| 11 | La atadura de Fenrir y la mano de Týr (enlaza con el prólogo) | Born in the Dark | ✔ 2026-12-12 |
| 12 | El pelo de Sif y la forja de Mjölnir | Forge of Svartalfheim | ✔ 2026-12-16 |
| 13 | Thor vestido de novia | The Bride in Thunder | ✔ 2026-12-19 |
| 14 | Thor pesca a Jörmungandr (solo Instagram; antes era el 15) | Thunder of the Gods | ✔ 2026-12-23 |
| 15 | La muerte de Baldr (solo Instagram; antes era el 17) | Inside the Lie | ✔ 2026-12-26 |
| 16 | Loki atado bajo la montaña (solo Instagram; antes era el 18) | Chains Beneath the Mountain | ✔ 2026-12-27 |
| 17 | Fimbulvetr y las señales del fin | Before the End Begins | ✔ 2026-12-30 |
| 18 | Ragnarök I: los gigantes marchan, Odín cae ante Fenrir | Before the End Begins | ✔ 2027-01-02 |
| 19 | Ragnarök II: Thor y Jörmungandr, Surtr quema el mundo | Thunder of the Gods | ✔ 2027-01-03 |
| 20 | El mundo renace (anunciado para el miér. 6 ene) | — | |

Quedan fuera del orden Útgarða-Loki (*Hall of Illusions*) y las manzanas de Iðunn: usarlos como mito suelto o episodio especial. En las tablas de Música y Tatuajes, la numeración de episodios es la antigua.

## Música

Las 10 canciones están regeneradas con Suno de pago y distribuidas con DistroKid (10 nov 2026). **El repositorio es público, así que en `audio/` solo hay fragmentos de 75 s** (el tramo con más energía de cada canción, con fundido de entrada y salida, 192 kbps). Nunca subas canciones enteras ni WAV: los originales están en el ordenador de Alfonso (`C:\Nordic Reign\` y `mp3/`), y las letras en `C:\Nordic Reign\letras.md`.

**Orden del álbum *Before the End Begins* (8 nov 2026, DistroKid/Spotify):** 1 Odin's Sacrifice · 2 Thunder of the Gods · 3 Inside The Lie · 4 Nine Days Below · 5 Forge of Svartalfheim · 6 Born in the Dark · 7 Hall of Illusions (en tiendas aún «Hall of Ilusions» hasta que DistroKid apruebe la corrección) · 8 The Bride in Thunder · 9 Chains Beneath the Mountain · 10 Before the End Begins (instrumental). Úsalo cuando se cite el álbum o se haga una lista de canciones; los episodios de la saga siguen la tabla de abajo, no el orden del álbum.

Uso: `nr.render(..., music="../audio/<archivo>.mp3", music_start=<segundo dentro del fragmento, 0–20>)` y añadir al texto de publicación "Soundtrack: <canción> by Nordic Reign".

| Archivo | Episodios | Fragmento (tramo de la canción) | Versión |
| --- | --- | --- | --- |
| `nine-days-below.mp3` | 6 | 1:43–2:58 | Instrumental (sin voz cantada) |
| `odins-sacrifice.mp3` | 7 | 0:00–1:15 | Instrumental |
| `inside-the-lie.mp3` | 9 (y opcional 17, Baldr: la letra habla de la manipulación de Loki) | 0:13–1:28 | Instrumental |
| `born-in-the-dark.mp3` | 10, 11 | 1:44–2:59 | Con voz cantada |
| `forge-of-svartalfheim.mp3` | 12 | 0:00–1:15 | Con voz cantada |
| `the-bride-in-thunder.mp3` | 13 | 0:08–1:23 | Con voz cantada |
| `hall-of-illusions.mp3` | 14 | 0:13–1:28 | Con voz cantada |
| `thunder-of-the-gods.mp3` | 15 | 0:02–1:17 | Con voz cantada |
| `chains-beneath-the-mountain.mp3` | 18 | 0:46–2:01 | Con voz cantada |
| `before-the-end-begins.mp3` | 19, 20 | 0:00–1:15 | Instrumental de origen (la canción no tiene letra) |

**Con narración solo valen las instrumentales**: la voz cantada choca con la del narrador. **Desde el 17 nov hay instrumental de las 6 que tenían voz** (Born in the Dark, Forge of Svartalfheim, The Bride in Thunder, Hall of Illusions, Thunder of the Gods, Chains Beneath the Mountain), sacada separando la voz de la mezcla (UVR MDX-Net, `engine/align/sep.py` con `STEM=1`; comprobado que el reconocimiento de voz no encuentra palabras en ella). Fragmentos en `audio/<slug>_inst.mp3` (mismo tramo que la tabla) y canciones enteras en `C:\Nordic Reign\mp3\instrumental\`. Para episodios con narración usa `_inst.mp3`; para vídeos sin voz puede seguir la versión con voz cantada. Si Alfonso saca los stems de Suno (8 dic), son algo más limpios y pueden sustituirlas.

## Tatuajes (pack de diseños)

Cada episodio de la saga tiene su diseño de tatuaje en **nudo vikingo** que cuenta la historia del episodio con un símbolo. Se generan con `tattoos/designs.py` (motor de entrelazado en `tattoos/knots.py`: cualquier curva se dibuja como banda con cruces alternos por encima/por debajo). Cada diseño produce: plantilla negra transparente de 3000 px, versión sobre blanco, vista previa oro sobre carbón y una tarjeta 1080×1350 con la historia.

| Episodio | Diseño | Símbolo | Estado |
| --- | --- | --- | --- |
| Prólogo | Gleipnir | Brazalete trenzado con Tiwaz | ✔ |
| 1 | Ginnungagap | Roseta alrededor del vacío, Isa y Kenaz | ✔ |
| 2 | Ymir's World | Nudo de cuatro lazos | ✔ |
| 3 | Yggdrasil | Tronco trenzado con tres copas y tres raíces | ✔ (mejorable con IA) |
| 4 | Ask & Embla | Dos troncos entrelazados | ✔ |
| 5 | The First War | Dos anillos unidos atravesados por Gungnir | ✔ |
| 6 | Nine Nights | Nudo de nueve lazos con Ansuz | ✔ |
| 7 | Thought & Memory | Huginn y Muninn (IA) sobre un nudo | ✔ |
| 8 | The Mead of Poetry | Cuerno con bandas entrelazadas | ✔ (mejorable con IA) |
| 9 | Sleipnir | Nudo de ocho lazos con Ehwaz | ✔ (mejorable con IA) |
| 10 | Born in the Dark | Trébol de tres lazos | ✔ |
| 11 | The Binding of Fenrir | Gleipnir cerrado en anillo con Tiwaz | ✔ (mejorable con IA) |
| 12 | Mjölnir | Silueta de colgante con nudo | ✔ |
| 13 | The Bride in Thunder | Mjölnir entre dos anillos | ✔ |
| 14 | Hall of Illusions | Nudo (3,5) | ✔ |
| 15 | Jörmungandr | Cuerpo trenzado + cabeza de dragón (IA) | ✔ |
| 16 | Iðunn's Apples | Cinco anillos entrelazados | ✔ |
| 17 | Baldr | Anillo de luz atravesado por el dardo | ✔ |
| 18 | Chains Beneath the Mountain | Arco de eslabones y gota de veneno | ✔ |
| 19 | Fimbulvetr | Nudo de seis lazos con Hagalaz | ✔ |
| 20 | Ragnarök | El anillo del lobo atrapa al sol (Sowilo) | ✔ (mejorable con IA) |
| 21 | Nine Steps | Mjölnir dentro de la serpiente | ✔ |
| 22 | The World Rises Again | Sol con Dagaz sobre mar trenzado | ✔ |

Todos los diseños de la saga están hechos (`tattoos/designs.py`, `tattoos/designs_saga.py`, resultado en `tattoos/out/`). La tarea semanal **no crea diseños nuevos**: usa el del episodio que toque. Solo si se añade un episodio que no esté en la tabla, crea uno geométrico siguiendo los ejemplos.

**Diseños con figura (cabezas de animales, cuervos, lobos):** la IA solo dibuja la cabeza o la figura y el motor hace el cuerpo entrelazado (ejemplo: `jormungandr()` y `tattoos/ai/README.md`). La generación con IA necesita el token de Hugging Face de Alfonso, que no se guarda en el repositorio, así que esos diseños se preparan por adelantado en sesiones con Alfonso; la tarea semanal solo los usa si ya existen. Si un episodio necesita figura y no hay diseño preparado, la tarea hace un diseño geométrico.

Para cada episodio nuevo: crea su diseño en `designs.py` antes de producir el vídeo (función con la curva, runas si aplican, título, capítulo y 4 líneas de historia en inglés). Reglas: geometría limpia, sin figuras humanas ni animales dibujados por código, nada de Othala alada, Sowilo doble ni Wolfsangel. **El vídeo del episodio termina con 3 s del diseño**: el dibujo en oro aparece sobre el fondo con el texto "This chapter, as a tattoo" y "Save it for your next tattoo". Guarda los archivos del diseño en `tattoos/out/<slug>/`.

**Cómo poner el cierre del tatuaje en el vídeo:** `END = nr.TattooEnd("../tattoos/out/<slug>/<slug>_gold.png", t0=DUR - 3.2)` y, al final de `frame()`, `END.draw(img, t)` (lo último, porque oscurece todo lo de detrás). Alarga `DUR` unos 3 s y termina las demás tarjetas antes de `t0`. Ejemplos: `v08_saga02.py`, `v10_saga03.py`.

**`tattoos/out/` y `tattoos/pack/` no están en el repositorio a propósito** (el repo es público y los diseños son el producto de pago). En una sesión nueva, antes de renderizar un episodio, genera su diseño: `cd tattoos && python3 designs_saga.py ep04` (episodios 3–22 salvo el 15) o `python3 designs.py ymir` (prólogo `gleipnir`, 1 `ginnungagap`, 2 `ymir`, 15 `jormungandr`). Nunca subas al repo los PNG de los diseños ni el PDF del pack.

**Pack de venta:** `python3 tattoos/make_pack.py` genera `tattoos/pack/NordicReign_NorseSaga_TattooPack.pdf` (portada, licencia de uso personal, índice y dos páginas por diseño: historia y plantilla) y `NordicReign_NorseSaga_Stencils.zip` (plantillas de 3000 px con fondo transparente). Si se mejora un diseño con IA, vuelve a generar el pack.

## Métricas semanales (cada domingo, antes de producir)

0. **Seguidores de TikTok = `TKEV07`** (el `TKEV01` es el número de vídeos del día).
1. Con Metricool (`getAnalyticsAvailableMetrics` y `getAnalyticsDataByMetrics`, blogId 7741806) lee los últimos 7 días de Instagram, TikTok y YouTube: seguidores, visualizaciones por vídeo, guardados, compartidos, comentarios y, si existen, retención o tasa de salto.
2. Compáralo con los escenarios (mes contado desde el 2 nov 2026):

| Red | Escenario | Mes 1 | Mes 3 | Mes 6 | Mes 12 |
| --- | --- | --- | --- | --- | --- |
| Instagram (seguidores) | Pesimista / Más probable / Optimista | 100 / 300 / 1.500 | 300 / 1.200 / 6.000 | 600 / 3.000 / 15.000 | 1.200 / 6.000 / 40.000 |
| TikTok (seguidores) | Pesimista / Más probable / Optimista | 50 / 300 / 2.000 | 200 / 1.500 / 10.000 | 500 / 4.000 / 25.000 | 1.000 / 8.000 / 60.000 |
| YouTube (suscriptores) | Pesimista / Más probable / Optimista | 10 / 50 / 300 | 40 / 200 / 2.000 | 100 / 600 / 8.000 | 250 / 1.500 / 25.000 |
| Mediana de visualizaciones por vídeo (IG / TikTok / YT), mes 3 | Más probable | 400 / 550 / 90 | | | |

3. Escribe `metrics/AAAA-MM-DD.md` con una tabla por red, el escenario en el que está cada una y el vídeo y la serie que mejor y peor han funcionado.
4. Ajusta la semana: si una serie lleva 3 semanas por debajo de la mitad de la mediana de la cuenta, sustitúyela esa semana por la serie que mejor funcione (nunca la saga). Anótalo en el informe.
5. Incluye un resumen de 3 líneas en el mensaje final.

## Estilo

- Vídeo vertical 1080×1920, 30 fps, texto en pantalla en inglés. Duración y voz: ver Reglas vigentes (desde el 8 dic todo lleva voz).
- Paleta: fondo #0E1116, losas #2B3038, texto #D6E2EE, secundario #8E99A6, único acento oro #E0A44A.
- Tipografía: Cinzel (títulos), EB Garamond (texto). Las runas se dibujan con `nr.draw_rune`, nunca con una fuente.
- Etiqueta de serie en y=196; contenido entre y=290 y y=1520. Un mensaje por pantalla, máx. ~8 palabras por línea.
- Gancho en los primeros 2 segundos.
- Voz de la cuenta (decidido 21 nov): nunca «we / our / us». Nordic Reign es una persona: primera del singular («I carve a new one», «Tell me») o neutro («on the profile», «Original music: …»). Vale para textos, primeros comentarios, carruseles, portadas, descripciones y respuestas.
- Imágenes: las de menos de 1.500 px están reescaladas con Real-ESRGAN (`engine/upscale.py`, x4plus para cuadros, x4plus-anime para grabados); el original queda en `images/original/`. Cuadros nuevos pequeños: reescalarlos antes de usarlos. Efecto 3D (`NR_PARALLAX`, engine/parallax.py): DESCARTADO el 21 nov; con estas pinturas apenas se nota y no compensa. No usarlo.

## Voz en off (decidido 5 nov: voz 6)

Narrador con **Kokoro-82M** (licencia Apache-2.0, uso comercial permitido), en local con CPU: sin token ni cuota, así que la tarea del domingo también puede usarlo. Siempre la misma voz: **`am_michael` (la «voz 6», elegida por Alfonso)**, fijada en `narrate.VOICE` y la misma velocidad para que suene igual en todos los vídeos. Es una voz sintética de la librería, no la imitación de nadie.
- Instalación en una sesión nueva: `pip install --break-system-packages kokoro-onnx` y descargar `kokoro-v1.0.onnx` y `voices-v1.0.bin` de las releases de GitHub `thewh1teagle/kokoro-onnx` (`model-files-v1.0`) en `engine/kokoro/`. El CDN de Hugging Face está bloqueado; GitHub releases funciona.
- Uso: ver `engine/narrate.py` y el ejemplo `v08v_saga02_voice.py` (segmentos `(t0, t1, texto)` sobre la línea de tiempo original; el vídeo se estira donde la frase lo necesita, la música baja bajo la voz y el audio se normaliza a −14 LUFS).
- Los nombres difíciles se escriben como suenan en el texto hablado (Ymir → "Eemeer", Vé → "Vay", Bergelmir → "Bergelmeer").
- **Dónde va la voz:** en todos los episodios de The Norse Saga (desde el Ep. 1) y en Hávamál (el texto en nórdico antiguo va sin voz: segmento con texto vacío `""`). El resto de series, sin voz salvo que Alfonso diga lo contrario. Para cada episodio: haz primero el script normal (`vNN_sagaXX.py`), luego su versión con voz (`vNNv_sagaXX_voice.py`, mismos segmentos que las tarjetas) y programa **solo la versión con voz** (`..._voz.mp4`).
- Con voz, marca en Metricool `instagramData.isAiGenerated = true`, `youtubeData.isAiGeneratedContent = true` y `tiktokData.isAigc = true` (la voz es sintética).
- El vídeo se alarga (Ep. 2: 34 → 44 s; Ep. 3: 38 → 57 s). Escribe frases cortas: menos de 60 s por episodio.
- `engine/voice.py` (Chatterbox en Hugging Face) queda como alternativa: suena más natural pero gasta la cuota gratuita de ZeroGPU (≈8 frases al día) y necesita el token, así que no sirve para la tarea automática.

## Estructura de un vídeo (checklist obligatorio, 5 nov)

Qué premian las plataformas: Instagram ordena los Reels por tiempo visto/finalización, «me gusta» por alcance y **envíos por DM por alcance** (la señal más fuerte para llegar a quien no te sigue). YouTube Shorts mira cuántos eligen verlo frente a cuántos deslizan y cuánto del vídeo se ve. En las dos, lo que decide es el primer segundo y que la recompensa llegue pronto.

Plantilla (30–45 s; nunca más de 60 s con voz):
1. **0–1 s · Gancho.** Imagen fuerte y una frase de ≤7 palabras **visibles desde el fotograma 0** (`Card(-0.8, ...)` y el cuadro con `window(t, -1.0, ...)`). La frase es una afirmación sorprendente o una pregunta, nunca un resumen. Bien: "Our world is made from a dead giant", "Tolkien didn't invent his dwarves' names". Mal: "Odin and his brothers killed Ymir" (es contexto, no gancho). La voz empieza en t≈0,35 s.
2. **1–4 s · Por qué importa.** Una línea de contexto.
3. **Cuerpo · 3–5 pasos de 3–5 s.** Cada paso cambia la imagen o añade algo que se mueve. Nunca más de 4 s con la misma imagen quieta. Máximo ~12 palabras en pantalla a la vez.
4. **A mitad · Segundo gancho.** Un giro ("All but one…", "But the poems disagree…") para frenar la caída del medio.
5. **Final · Recompensa + llamada.** La recompensa nunca después del 80 % del vídeo. Termina con una pregunta **de opinión o de identidad**, no de dato (desde el 10 nov: en los competidores, «¿vivirías en la época vikinga?» saca 144 comentarios; las de examen, casi ninguno). Bien: "Would you have taken Odin's deal?", "Which god would you follow?", "Clean or filthy? Vote.", "Would you trade an eye for wisdom?". Mal: "Ox, slag or rain?" (pregunta de examen) o "Did you know this?". Se contesta con una palabra o una elección. También vale un motivo para enviarlo ("Send this to…"). Lo mismo para el texto de la publicación y la última diapositiva de los carruseles. En la saga, enlace al siguiente episodio y 3 s del tatuaje (motivo para guardar).
6. **Texto de la publicación:** primera línea = el gancho; máximo 5 hashtags (10 en la publicación aparte de TikTok, ver «Cambios del 24 nov»); una frase para enviar o guardar cuando tenga sentido.

Antes de programar, revisa: ¿el fotograma 0 tiene imagen + gancho? ¿hay algún tramo >4 s sin cambio visual? ¿dura menos de 45 s (60 s con voz)? ¿la pregunta final se contesta con una palabra?

Cómo medir (desde 10–14 vídeos publicados, no antes): % que elige verlo (YouTube), visionado medio en % y envíos + guardados por alcance (Instagram). Las visualizaciones solas no dicen nada.

## Imágenes (obligatorio: nada de vídeos solo con texto)

La imagen debe cambiar cada 3–4 segundos y siempre haber movimiento (empuje lento de cámara, capas, partículas). El texto va arriba (y 290–560) o abajo (y 1440–1520) y la ilustración ocupa el centro.

1. **Episodios de la saga: pinturas de dominio público** (al menos una por episodio, en la escena clave). Artistas fallecidos hace más de 70 años: Carl Emil Doepler, Johannes Gehrts, Lorenz Frølich, Mårten Eskil Winge, W. G. Collingwood, Georg von Rosen, John Bauer, Nicolai Abildgaard, Arthur Rackham (Ring, 1910–11).
    - Cómo descargarlas: la API de Commons suele responder 429. Busca el nombre exacto del archivo con WebSearch ("commons.wikimedia.org File <obra> <autor>") y descárgalo directamente de `upload.wikimedia.org` construyendo la ruta con el MD5 del nombre (`h = md5(nombre)`; `https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{nombre}`), con User-Agent `NordicReignVideoBot/1.0 (https://github.com/alfonsogervascastro/nordic-reign-media)`. Si da 429, prueba la miniatura estándar `.../thumb/{h[0]}/{h[:2]}/{nombre}/960px-{nombre}`, espera 30–60 s entre intentos y no insistas más de 3 veces: si no hay forma, usa siluetas.
    - Guarda la imagen en `images/` (nombre `autor_obra_año.jpg`) y añádela a `images/CREDITS.md`. Mira la imagen antes de usarla.
    - Móntala con `nr.Painting(path, w, h, cy=..., focus=..., crop=...)`: aplica el tratamiento de marca (duotono azul/oro), bordes difuminados y empuje lento. Ejemplos en `v07_saga01.py` (Odín de Rosen) y `v01_gleipnir.py` (Týr y Fenrir de Bauer).
    - Cita la obra en pantalla (B 30 px, y≈1530: "Art: <autor>, <obra>, <año>") y en el texto de la publicación.
    - Ya en `images/`: Rosen (Odín caminante), Bauer (Týr y Fenrir), Abildgaard (Ymir y Auðumbla), Frølich (Ymir asesinado, 1895; usada en Ep. 2), Bagge (Yggdrasil, 1847; usada en Ep. 3 entera y en tres detalles), uro de Hamilton Smith (1827; Uruz). Truco que funcionó el 4 nov: cuando la miniatura da 429 por "robot policy", el **original** (sin `/thumb/`) a veces sí baja; espera 8–10 s entre peticiones. Fallaron: `The_Ash_Yggdrasil_by_Friedrich_Wilhelm_Heine.jpg` y el manuscrito Codex Regius.
2. **Ilustración por código: solo atmósfera, nunca figuras.** Alfonso ve poco logrados los personajes y animales dibujados por código y el salto de estilo con las pinturas. Por eso el código solo dibuja lo que queda bien: cielo, niebla, resplandores de fuego y hielo, acantilados y montañas en silueta, Yggdrasil, ojos brillando en la oscuridad, cadenas, runas talladas y partículas (`scenes.py`, `v07_saga01.py`). **Personas, dioses y animales solo aparecen en pinturas.** Si una escena necesita una figura y no hay pintura, se resuelve con atmósfera y texto. Dibuja las formas en capas separadas y combínalas con `alpha_composite`: `ImageDraw` sobre RGBA reemplaza píxeles, no los mezcla.
3. No usar imágenes generadas con IA salvo que Alfonso las suba a `images/ai/`; en ese caso marcar `isAiGenerated` / `isAiGeneratedContent` en Metricool.
4. Nunca fotos de personas reales ni de tatuajes ajenos.

## Reglas de rigor

- Separar siempre lo histórico (fuentes medievales, arqueología) de lo moderno (lecturas del siglo XX). Citar la fuente en pantalla o en el texto de la publicación.
- Vikingos sin cascos con cuernos.
- Elder Futhark ≈ 150–800 d. C.; los vikingos usaban el Younger Futhark. No decir "runas vikingas" del Elder Futhark.
- Algiz y Othala: presentarlas con su contexto histórico. Nunca dibujar Othala con alas, Sowilo doble ni Wolfsangel.
- Hávamál: solo la traducción de dominio público de Bellows (1923).
- Nada de tatuajes de otras personas.
- No suavizar una fuente para que quede simpática (lección del 21 nov: en el vídeo del baño, «stole the local women's hearts» suavizaba a John of Wallingford, que habla de asediar la virtud de las casadas y hacer concubinas a las hijas de nobles; un comentario lo señaló). Parafrasear con el tono real y decir quién lo escribió y cuándo.

## Banco de temas para las series satélite

**Words from the North:** Midgard → Middle-earth · Bluetooth (Harald Bluetooth, iniciales en Younger Futhark) · *husband* (húsbóndi) · *law* (lagu) · *ugly* (uggligr) · *ransack* · *skull*, *skin*, *knife* · *Hel* y *hell* (cognados, no préstamo).

**Real Vikings (personas y tumbas reales, siempre con fuente y separando lo probado de lo supuesto):** ~~la guerrera de Birka (Bj 581)~~ ✔ 27 nov · ~~las dos mujeres del barco de Oseberg (834)~~ ✔ 4 ene · Harald Bluetooth y las piedras de Jelling · el hombre de Gokstad · la fosa de Ridgeway Hill (Dorset, unos 50 escandinavos ejecutados) · Guðríðr Þorbjarnardóttir, la viajera de Vinland · el funeral del jefe rus que describe Ibn Fadlan (922) · la piedra de Glavendrup (Ragnhildr) · los guerreros de los barcos de Salme (Estonia, c. 750).

**Myth vs History:** cascos con cuernos (✔ programado 13 nov) · los vikingos se lavaban (laugardagur, "día de baño") · no bebían en cráneos (error de Ole Worm, 1636) · ~~"vikingo" era una actividad, no un pueblo~~ ✔ 1 ene · L'Anse aux Meadows · el nombre "Valknut" es moderno · el Vegvísir es del siglo XIX.

**Show vs Sagas (desde el 8 dic; comprobar cada dato en la fuente al producir):**
- *Vikings* (serie, 2013) · Lagertha solo aparece en un libro: Saxo Gramático, *Gesta Danorum* (libro 9, c. 1200), como «Lathgertha».
- *Vikings* · Ragnar Lothbrok es leyenda (Saxo; *Ragnars saga loðbrókar*); que existiera es dudoso. Sus «hijos» sí son históricos: el Gran Ejército Pagano llega a Inglaterra en 865 (Crónica anglosajona).
- *Vikings* · Rollo existió (Hrólfr, tratado de Saint-Clair-sur-Epte, 911), pero no era hermano de Ragnar y vivió décadas después de Lindisfarne (793).
- *Vikings* · Ivar «el Deshuesado»: el apodo es real, su significado no se sabe; las fuentes no lo describen lisiado.
- *Vikings* / *AC Valhalla* · el «águila de sangre»: ¿ritual real o mala lectura de un poema? (Frank, 1984; Murphy et al., *Speculum*, 2022).
- *God of War* (2018) · Freya casada con Odín: en las fuentes, la esposa de Odín es Frigg; Freyja es de los Vanir y su marido es Óðr (hay estudiosos que creen que eran la misma diosa).
- *God of War* · Mímir, una cabeza que habla: eso sí sale en las fuentes (*Ynglinga saga* 4: Odín conserva la cabeza con hierbas y conjuros).
- *God of War* · Baldr no siente nada: en Snorri todo juró no dañarle menos el muérdago (*Gylfaginning* 49).
- Marvel *Thor* · Loki no es hermano adoptivo de Thor: es hermano de sangre de Odín (*Lokasenna* 9).
- Marvel *Thor* · el mango corto de Mjölnir: un tábano (Loki) le picó en el ojo al herrero (*Skáldskaparmál*).
- Marvel *Thor* · Thor necesitaba guantes de hierro y un cinturón de fuerza para usar el martillo (*Gylfaginning* 21); en las fuentes, Thor es pelirrojo.
- *The Northman* (2022) · Amleth sale de Saxo (libros 3–4), y de ahí viene *Hamlet*.
- *Vinland Saga* (manga/anime) · Thorfinn Karlsefni existió y fue a Vinland (*Grænlendinga saga*); Askeladd es inventado; Thorkell el Alto, real.
- *Vikings: Valhalla* · Freydís en las sagas no es una heroína: mata a hachazos a cinco mujeres (*Grænlendinga saga* 7).

**Hávamál/kennings:** estrofas 76–77 ("Cattle die, kinsmen die…") · el huésped · la moderación al beber · "corcel del mar" = barco · "mar de heridas" = sangre · "hidromiel de Odín" = poesía · "cráneo de Ymir" = cielo.

**Runas (orden):** Fehu ✔ · Uruz · Thurisaz · Ansuz · Raidho · Kaunan · Gebo · Wunjo · Hagalaz · Naudiz · Isa · Jera · Eihwaz · Perthro · Algiz (con contexto) · Sowilo · Tiwaz · Berkano · Ehwaz · Mannaz · Laguz · Ingwaz · Othala (con contexto, sin alas) · Dagaz.

## Pendientes

- **Programado hasta el lunes 7 dic (producido el 11 nov, a petición de Alfonso).** Domingo 15 nov: ✔ hecho (informe `metrics/2026-11-15.md`, línea base de horas anotada; semana 16–22 verificada). Domingo 22 nov: ✔ hecho (informe `metrics/2026-11-22.md`; base de YouTube completada; horas sin cambios hasta el 6 dic; 22–30 nov verificado). Domingo 29 nov: además, comparar A/B de ganchos (reel normal vs `TRIAL_REEL` de las 21:00) y volver a comparar horas con los vídeos del 19–23 nov a 8 días. Domingo 29 nov: ✔ hecho (informe `metrics/2026-11-29.md` con A/B del gancho y horas; vídeo de noticias de noviembre programado el 1 dic 12:00 en IG, TikTok y YouTube; 29 nov–7 dic verificado). Domingo 6 dic: métricas, fijar las horas definitivas y producir la semana del 8 al 14 dic (martes 8 SHOW vs SAGAS, el primero: Lagertha en *Vikings* frente a Saxo; miércoles 9 Ep. 10 «Los hijos de Loki», con voz y `audio/born-in-the-dark_inst.mp3`; jueves 10 palabras; viernes 11 REAL VIKINGS; sábado 12 Ep. 11 «La atadura de Fenrir», con voz; domingo 13 Hávamál con voz; lunes 14 runa 6/24 Kaunan, ya anunciada) y sus 2 carruseles (miércoles Myth vs History, viernes tatuaje del Ep. 8); con portadas (`covers.py`), primer comentario e historias diarias de 18:30 para esos 7 días. Alfonso usa Claude casi a diario: si en una sesión con él ya se ha producido esa semana, la tarea del domingo solo verifica. Ojo: la prueba de Metricool Starter acaba hacia el 10 dic; si la API da error de límite, avisar a Alfonso. **6 dic: la tarea no produjo nada (se paró por el límite de uso de la cuenta); la semana 8–15 dic se produjo y programó a mano el 8 dic** (vídeo principal diario + short NORSE MYTHS de las 21:00 del 9 al 15 + estribillo Born in the Dark el 10; carruseles de esa semana no hechos, a la espera de la tabla única de reglas). **La semana 16–22 dic se produjo el 11 dic**: el domingo 13 solo métricas (y comprobar Ep. 11 con el título nuevo); el domingo 20, producir del 23 al 29 dic. **13 dic: ✔ hecho** (informe `metrics/2026-12-13.md`; 13–22 dic verificado; el título del Ep. 11 aún sin datos en YouTube, se mira el 20; listas de YouTube del 6–12 dic pendientes por falta de navegador). **20 dic: ✔ hecho** (informe `metrics/2026-12-20.md`; semana 23–29 dic producida y programada, 41 publicaciones). **Domingo 27 dic:** métricas (Ep. 13 a una semana, prueba de apertura en TikTok con retención) y producir del 30 dic al 5 ene, con las noticias del martes 5 ene (o dejarlas para el 3 ene).
- **Metricool Starter:** Alfonso lo contrata el 10 nov. Si `createScheduledPost` da error de límite, el plan aún no está activo: avísale. Con Starter activo, añadir como competidores (desde la web de Metricool, Analytics → Competidores) runar.hall y thevikingchronicles.
- **Resumen mensual de noticias vikingas (aprobado 10 nov):** la tarea del domingo 29 nov produce un VÍDEO extra (no carrusel, decidido 22 nov), de 30 s como máximo y con el gancho nuevo de `engine/hook.py`, para el **martes 1 dic, 12:00** (IG + TikTok): 4–5 novedades del mes (arqueología, hallazgos, estudios) con fuente y fecha en cada diapositiva, buscadas con WebSearch; solo fuentes fiables (museos, universidades, revistas científicas, prensa seria). Repetir el primer martes de cada mes. En YouTube también, como Short a la misma hora. **Hecho el de noviembre** (`engine/v35_news_nov.py`, etiqueta `VIKING NEWS · <MES>`): sin fotos de los hallazgos (licencias), los objetos se dibujan por código (broches, espada, moneda, barco, hélice) y el texto lo dice («Illustrations drawn for this video»). Portada con clave `<fecha>_news` en `COVERS` (sin historia). Primer comentario: el de música. Siguiente: martes 5 ene (lo produce la tarea del domingo 3 ene).
- **[SUSPENDIDO 24 nov, ver Reglas vigentes] Reel semanal con audio oficial de Instagram:** la cuenta es de Empresa y sus canciones SÍ salen en la app, pero no en la API de Metricool. Una vez por semana (el vídeo sin voz que mejor encaje), prográmalo solo para Instagram con `autoPublish = false` y una versión del MP4 sin música (`*_nomusic.mp4`): Metricool avisa a Alfonso en el móvil y él lo publica eligiendo la canción en la app. TikTok y YouTube de ese día, con el audio incrustado como siempre.
- **Vigilar (15 nov):** TikTok clavado en ~250 vistas por vídeo desde el 7 nov (Fehu y Prólogo, sin distribuir); Myth vs History y el primer carrusel muy flojos en Instagram. Si el 6 dic siguen igual, proponer cambios a Alfonso (no tocar lo programado sin su OK).
- **Antes de producir, mira `getScheduledPosts` y produce solo los días que falten.**
- Temas ya usados (no repetir): días de la semana, palabras nórdicas en inglés, enanos de Tolkien, Týr = «dios», «rune» = secreto (rún, raunen), cascos con cuernos, vikingos y el baño (laugardagr), vikingos en América (carrusel), ¿se tatuaban? (carrusel), Birka Bj 581 (Real Vikings), grafitis vikingos (carrusel), nombre de Odín = furia, berserkers y setas, Hávamál 76, 55, 47 y 1, nombres ASTRID, ERIK, SIGRID, FREYA e INGRID. Semana 23–29 dic: husband, palabras nórdicas de la cena de Navidad, Gudrid, Egil Skallagrimsson, copas de cráneo (Ole Worm), Heimdall en God of War, Sköll y Hati, jabalí de Yule, Litr, guantes de Thor, Thökk, Skidbladnir, Hávamál 36, Wunjo. Semana 30 dic–5 ene: scale / skál, «viking» como actividad, Oseberg, el martillo de Marvel y los dignos, Loki contra Logi, einherjar, manzanas de Iðunn, piedra de Hrungnir, dedo de Aurvandil, Hávamál 68, Hagalaz.
- **Mejoras de calidad (pedido por Alfonso, 11 nov):** cada vez que el motor mejore (efectos nuevos, mejores pinturas o montaje, voz, música, plantillas), avísale en el resumen con un ejemplo y propón aplicarlo a las series que ya existen; no cambies las series ya programadas sin su OK.
- Imagen pendiente de descargar: `Arbo-Valkyrien_1864.jpg` (Peter Nicolai Arbo, valquiria; Wikimedia dio 429 el 6 nov). Úsala para un vídeo de palabras sobre «valkyrja» = «la que elige a los caídos».

## Cómo producir y programar

1. `cd engine` y crear un script por vídeo siguiendo los ejemplos (`v07_saga01.py` para episodios, `v06_fehu.py` para runas, `v03_name.py` para nombres, `v05_words.py` para palabras, `v04_horns.py` para mito vs. historia). Siempre con `nr.Label`.
2. `python3 vXX.py stills` → mirar los fotogramas antes del render; luego `python3 vXX.py`.
3. Copiar los `.mp4` a `AAAA-MM/` con el nombre `AAAA-MM-DD_<serie>_<tema>.mp4` y hacer push a `main`.
4. URL pública: `https://raw.githubusercontent.com/alfonsogervascastro/nordic-reign-media/main/AAAA-MM/<archivo>.mp4`.
5. Programar con Metricool `createScheduledPost`: providers instagram + youtube + tiktok, `instagramData.type = REEL`, `youtubeData.type = short`, `madeForKids = false`, `category = EDUCATION`, título de YouTube terminado en `#shorts` (episodios: "The Norse Saga Ep. n: <título> | #shorts"), y `tiktokData` con `title` (obligatorio; el mismo título sin `#shorts`), `privacyOption = PUBLIC_TO_EVERYONE`, `isAigc = false`.
6. **Máximo 5 hashtags** en Instagram y YouTube (límite de Instagram desde finales de 2025). **TikTok va en publicación aparte** a la misma hora, con 10 (los 5 + 5 generales; ver «Cambios del 24 nov»). Por tanto, el paso 5 queda: una publicación Instagram (REEL), otra TikTok y otra YouTube.
7. **Portada propia (desde el 16 nov):** añadir la entrada del día a `COVERS` en `engine/covers.py` (fecha, etiqueta de serie, título en dos líneas, cuadro o `("runes", [...])` / `("name", "Nombre")`) y `python3 covers.py` → `AAAA-MM/covers/<fecha>_cover.jpg` y `<fecha>_story.jpg`. Push y pasar la portada en `videoThumbnailUrl` (URL raw de GitHub) en la publicación de **Instagram + TikTok** (no en la de YouTube; YouTube solo la muestra en canales verificados). Con `videoThumbnailUrl` **no** se envía `videoCoverMilliseconds`. Todo lo importante dentro del 3:4 central (y 240–1680), que es lo que enseña la cuadrícula de Instagram.
8. **Primer comentario (desde el 16 nov)** en `firstCommentText` de la publicación IG + TikTok, según la serie:
   - Nombres: "Drop your name below 👇 I carve a new one every week."
   - Saga: "Missed the start? The whole Norse Saga is on the profile, from the prologue." (si suena una canción del álbum: "🎧 Original music: <canción>, by Nordic Reign. Missed the start? The whole Norse Saga is on the profile.")
   - Hávamál: "Hávamál has 164 stanzas. Which one should I do next?"
   - Palabras, runas, Myth vs History, Real Vikings: "🎧 Original music: Nordic Reign, from the album Before the End Begins. Link in bio."
9. **Historia diaria de Instagram (desde el 16 nov):** cada día a las **18:30**, publicación solo Instagram con `instagramData.type = STORY`, `media` = `<fecha>_story.jpg`, **sin texto** y `firstCommentText` vacío. Los días del reel de nombre con audio oficial (Instagram manual), la historia sale igual: Alfonso publica el reel antes de las 18:30.
9b. **Destacados de Instagram (desde el 23 nov):** 6 destacados, uno por serie, con portada de runa dorada en anillo (`engine/highlights.py` → `highlights/<slug>_cover.jpg`) y una historia de presentación como primera historia (`<slug>_intro.jpg`): SAGA (Dagaz; saga), RUNES (Fehu; runas y nombres), WORDS (Ansuz; Words from the North), HISTORY (Raidho; Myth vs History y Real Vikings), HÁVAMÁL (Kenaz) y MUSIC (Laguz; álbum y lyric videos). La API no permite añadir a destacados: lo hace Alfonso desde el móvil (Archivo de historias → historia → Destacar). En el resumen de cada domingo, decirle qué historias de la semana van a cada destacado. Nunca destacar tatuajes ajenos.
10. **Sin desnudos en los cuadros** (ni grabados): desde el 20 nov, por precaución con Instagram (el Ep. 4, con Ask y Embla desnudos de Frølich, apenas se repartió allí).
11. **Listas de YouTube:** cada domingo, con Chrome, añadir los Shorts publicados en la semana a su lista (The Norse Saga / Runes / Words from the North); Metricool no lo hace.
12. Comprobar con `getScheduledPosts` y actualizar el registro y la tabla de episodios.

## Registro de publicaciones

| Fecha | Serie | Tema | Archivo |
| --- | --- | --- | --- |
| 2026-11-04 | The Norse Saga · Prólogo | Gleipnir y Fenrir | 2026-11/2026-11-04_saga-prologue_gleipnir_a2.mp4 |
| 2026-11-05 | Words from the North | Días de la semana | 2026-11/2026-11-05_words_days_a2.mp4 |
| 2026-11-06 | Your name in runes | Llamada + ejemplo ASTRID | 2026-11/2026-11-06_name_astrid_a2.mp4 |
| 2026-11-07 | The Norse Saga · Ep. 1 | Ginnungagap → Odín | 2026-11/2026-11-07_saga-ep01_ginnungagap_voz.mp4 (con voz) |
| 2026-11-08 | Words from the North | window, sky, egg, berserk, they | 2026-11/2026-11-08_words_old-norse_a2.mp4 |
| 2026-11-09 | Rune 1/24 | Fehu | 2026-11/2026-11-09_rune01_fehu_a2.mp4 |
| 2026-11-11 | The Norse Saga · Ep. 2 | El mundo hecho de Ymir (+ tatuaje, con voz) | 2026-11/2026-11-11_saga_ep02_ymir_voz2.mp4 |
| 2026-11-12 | Words from the North | Los enanos de Tolkien vienen de la Völuspá; Midgard | 2026-11/2026-11-12_words_tolkien-dwarves.mp4 |
| 2026-11-13 | Myth vs History | Cascos con cuernos | 2026-11/2026-11-13_myth-vs-history_horns_a2.mp4 |
| 2026-11-14 | The Norse Saga · Ep. 3 | Yggdrasil (+ tatuaje, con voz) | 2026-11/2026-11-14_saga_ep03_yggdrasil_voz2.mp4 |
| 2026-11-15 | Hávamál | Estrofa 76 ("Deyr fé", con voz) | 2026-11/2026-11-15_havamal_76_voz.mp4 |
| 2026-11-10 | Your name in runes | ERIK | 2026-11/2026-11-10_name_erik.mp4 |
| 2026-11-16 | Rune 2/24 | Uruz | 2026-11/2026-11-16_rune02_uruz.mp4 |
| 2026-11-17 | Your name in runes | SIGRID | 2026-11/2026-11-17_name_sigrid.mp4 |
| 2026-11-18 | The Norse Saga · Ep. 4 | Ask y Embla (+ tatuaje, con voz) | 2026-11/2026-11-18_saga_ep04_ask-embla_voz.mp4 |
| 2026-11-19 | Words from the North | Týr = «dios», mismo origen que deus y Zeus; Tuesday | 2026-11/2026-11-19_words_tyr.mp4 |
| 2026-11-20 | Myth vs History | ¿Vikingos sucios? laugardagr, peines, Ibn Fadlan | 2026-11/2026-11-20_myth-vs-history_bath.mp4 |
| 2026-11-21 | The Norse Saga · Ep. 5 | Guerra Æsir–Vanir (+ tatuaje, con voz) | 2026-11/2026-11-21_saga_ep05_aesir-vanir_voz.mp4 |
| 2026-11-22 | Hávamál | Estrofa 55 («no seas demasiado sabio», con voz) | 2026-11/2026-11-22_havamal_55_voz.mp4 |
| 2026-11-23 | Rune 3/24 | Thurisaz (þ, «Ye Olde») | 2026-11/2026-11-23_rune03_thurisaz.mp4 |
| 2026-11-13 12:00 | Carrusel · tatuaje | Ymir's World (Ep. 2) | 2026-11/carousels/tattoo_ep02_ymir_1-5.jpg |
| 2026-11-15 10:00 | Extra | Pause to find your rune (24 runas) | 2026-11/2026-11-15_extra_find-your-rune.mp4 |
| 2026-11-18 12:00 | Carrusel · Myth vs History | 5 things Vikings never did | 2026-11/carousels/myths_vikings-never_1-7.jpg |
| 2026-11-21 10:00 | Carrusel · Myth vs History (hacia el pack) | Were Vikings tattooed? (Ibn Fadlan 922; posible, no probado) | 2026-11/carousels/tattoos_were-vikings-tattooed_1-7.jpg |
| 2026-11-24 | Your name in runes | FREYA (IG con audio oficial, aviso al móvil) | 2026-11/2026-11-24_name_freya_m.mp4 (IG: _nomusic) |
| 2026-11-25 | The Norse Saga · Ep. 6 | Nine Nights (voz, Nine Days Below) | 2026-11/2026-11-25_saga_ep06_nine-nights_voz.mp4 |
| 2026-11-25 12:00 | Carrusel · Myth vs History | Vikings in America (Vinland, 1021, Kensington) | 2026-11/carousels/vinland_vikings-in-america_1-7.jpg |
| 2026-11-26 | Words from the North | «Rune» = secreto | 2026-11/2026-11-26_words_rune_m.mp4 |
| 2026-11-27 | Real Vikings | Birka Bj 581 | 2026-11/2026-11-27_real-vikings_birka_m.mp4 |
| 2026-11-27 12:00 | Carrusel · tatuaje | Nine Nights (Ep. 6) | 2026-11/carousels/tattoo_ep06_nine_nights_1-5.jpg |
| 2026-11-28 | The Norse Saga · Ep. 7 | El ojo y los cuervos (voz, Odin's Sacrifice) | 2026-11/2026-11-28_saga_ep07_ravens_voz.mp4 |
| 2026-11-29 | Hávamál | Estrofa 47 («man is man's delight», voz) | 2026-11/2026-11-29_havamal_47_voz.mp4 |
| 2026-11-30 | Rune 4/24 | Ansuz | 2026-11/2026-11-30_rune04_ansuz_m.mp4 |
| 2026-12-01 | Your name in runes | INGRID (IG con audio oficial, aviso al móvil) | 2026-12/2026-12-01_name_ingrid_m.mp4 (IG: _nomusic) |
| 2026-12-01 12:00 | Vídeo · noticias del mes (IG, TikTok y YouTube, publicaciones separadas) | Noviembre: tumba de Isla de Man, moneda de Olaf Haraldsson (Mørstad), túmulo bajo Grønhaug, ADN (Nature) | 2026-12/2026-12-01_news_november_hA.mp4 (`engine/v35_news_nov.py`; portada `covers/2026-12-01_news_cover.jpg`) |
| 2026-12-02 | The Norse Saga · Ep. 8 | El hidromiel de la poesía (voz, fondo generado) | 2026-12/2026-12-02_saga_ep08_mead_voz.mp4 |
| 2026-12-02 12:00 | Carrusel · Myth vs History | Viking graffiti (Hagia Sophia, Pireo, Maeshowe, Groenlandia, Rök) | 2026-12/carousels/graffiti_viking-graffiti_1-7.jpg |
| 2026-12-03 | Words from the North | Óðinn = furia (óðr, Wut, Adam de Bremen) | 2026-12/2026-12-03_words_odin-name_m.mp4 |
| 2026-12-04 | Myth vs History | Berserkers y setas (Ödmann 1784) | 2026-12/2026-12-04_myth-vs-history_berserkers_m.mp4 |
| 2026-12-04 12:00 | Carrusel · tatuaje | Huginn y Muninn (Ep. 7) | 2026-11/carousels/tattoo_ep07_ravens_1-5.jpg |
| 2026-12-05 | The Norse Saga · Ep. 9 | La muralla de Asgard y Sleipnir (voz, Inside the Lie) | 2026-12/2026-12-05_saga_ep09_wall_voz.mp4 |
| 2026-12-06 | Hávamál | Estrofa 1 («check the doors», voz) | 2026-12/2026-12-06_havamal_01_voz.mp4 |
| 2026-12-07 | Rune 5/24 | Raidho | 2026-12/2026-12-07_rune05_raidho_m.mp4 |
| 8–22 dic | (todas) | Ver ESTADO.md, secciones 8, 11 y 12 dic | `2026-12/` |
| 2026-12-23 | Saga Ep. 14 (IG) · Words: husband (YT, TT) · 21:00 Sköll | | `_saga_ep14_fishing_ig` · `_words_husband_yttk` · `shorts/_short_sunwolf` |
| 2026-12-24 | Words: cena de Navidad · 21:00 jabalí de Yule | | `_words_christmas` · `shorts/_short_yuleboar` |
| 2026-12-25 | Real Vikings: Gudrid · 21:00 Litr | | `_real_gudrid` · `shorts/_short_litr` |
| 2026-12-26 | Saga Ep. 15 (IG) · guantes de Thor (YT, TT) · 21:00 Thökk | | `_saga_ep15_baldr_ig` · `_myths_gloves_yttk` · `shorts/_short_thokk` |
| 2026-12-27 | Saga Ep. 16 (IG) · Real Vikings: Egil (YT, TT) · 21:00 Hávamál 36 | | `_saga_ep16_loki_ig` · `_real_egil_yttk` · `shorts/_short_havamal36` |
| 2026-12-28 | Myth vs History: copas de cráneo · 21:00 runa 8 Wunjo (YT) | | `_myth_skulls` · `shorts/_rune_wunjo` |
| 2026-12-29 | Show vs Sagas: Heimdall · 21:00 Skidbladnir | | `show/_show_heimdall` · `shorts/_short_pocketship` |
| 2026-12-30 | Saga Ep. 17 (IG cine; YT, TT) · 21:00 Loki contra Logi | | `_saga_ep17_fimbulwinter_ig_cine` · `_yttk` · `shorts/_short_logi` |
| 2026-12-31 | Words: scale / skál · 21:00 einherjar (YT), mapa del Ragnarök (TT) | | `_words_scale` · `shorts/_short_einherjar` · `shorts/_map_ragnarok` |
| 2027-01-01 | Völund y las copas de cráneo · 21:00 Iðunn | | `2027-01/_myth_volund` · `shorts/_short_idunn` |
| 2027-01-02 | Saga Ep. 18 · 21:00 piedra de Thor (YT), mapa de París 885 (TT) | | `_saga_ep18_odin` · `shorts/_short_whetstone` · `shorts/_map_paris` |
| 2027-01-03 | Saga Ep. 19 · 21:00 Hávamál 68 (YT), mapa de Hild (TT) | | `_saga_ep19_thor` · `shorts/_short_havamal68` · `shorts/_map_hild` |
| 2027-01-04 | Oseberg (YT, TT) · piedra de Thor (IG) · 21:00 «viking no era un pueblo» (YT) | | `_real_oseberg` · `shorts/2027-01-02_short_whetstone` · `_myth_viking` |
| 2027-01-05 | Show vs Sagas: martillo de Marvel · 21:00 dedo de Aurvandil (en TikTok, versión de recortes de papel) | | `show/_show_worthy` · `shorts/_short_toe` |

Desde el 10 nov, los vídeos sin voz del 12 al 23 nov se sustituyeron por versiones con canción (`*_m.mp4`): 12 Forge of Svartalfheim, 13 Thunder of the Gods, 16 Hall of Illusions, 17 The Bride in Thunder, 19 Born in the Dark, 20 Inside the Lie, 23 Before the End Begins.

**Lyric videos (YouTube, formato largo):** para canciones nuevas usa `engine/lyric_video.py lyrics/<slug>.json <canción> <salida.mp4>` (config JSON con tiempos de Suno, pinturas y tarjetas; ver docstring). Ejemplos anteriores: `engine/lyric_nine_days_below.py` (16:9, letra sincronizada con los tiempos por palabra de Suno, `aligned_lyrics`). El MP4 lleva la canción entera: **nunca al repo**; está en `C:\Nordic Reign\videos\` y lo sube Alfonso a mano. Tras subir el primero, pedir el Canal Oficial de Artista en DistroKid (`distrokid.com/YouTubeOfficialArtistChannels/`).
- **Desde el 16 nov, sin Suno:** los tiempos por palabra salen del propio audio. `engine/align/`: `sep.py` separa la voz (UVR MDX-Net de sherpa-onnx, trozos de 10 s en procesos aparte para no agotar la memoria), `asr.py` la transcribe con Parakeet TDT (tiempos por token), `align.py` empareja lo reconocido con `letras.md` (los estribillos repetidos salen solos) y `make_cfg.py spec_<canción>.py` escribe `engine/lyrics/<slug>.json` con las correcciones a mano del spec (FIX/ADD/DROP) y parte las líneas largas en dos. Modelos (GitHub releases de k2-fsa/sherpa-onnx; Hugging Face está bloqueado en el contenedor): `asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2` y `source-separation-models/UVR_MDXNET_Main.onnx` en `/home/claude/models/`; `pip install sherpa-onnx soundfile`. Revisar siempre la tabla que imprime `align.py` y la energía de la voz en los huecos: el reconocimiento falla en gritos y notas largas. Wikimedia limita las descargas desde el contenedor (429): bajar los cuadros por el ordenador de Alfonso (`device_bash` → `Downloads/nordic-reign-art/`). Antes de entregar, revisar los tramos donde la energía de la voz sigue alta pero no hay líneas: ahí el reconocimiento se ha saltado letra (pasó en Thunder 98–110 y 168–185 y en Chains 163–185; se arregló repitiendo el reconocimiento en ventanas cortas de 10–14 s). Ninguna tarjeta puede empezar mientras se canta. En `art`, sexto valor = opacidad (0,5 para grabados claros sobre papel blanco).
- **Hechos el 16 nov (7):** Thunder of the Gods, Forge of Svartalfheim, Born in the Dark, Hall of Illusions, The Bride in Thunder, Chains Beneath the Mountain y Before the End Begins (instrumental, «Official Visualizer», solo cuadros y tarjetas con la historia del Ragnarök). En `C:\Nordic Reign\videos\` con su `youtube-<slug>.txt` (título, descripción, letra, etiquetas y fecha sugerida: el día antes de su episodio).

## Tatuajes con objetos vikingos reales (aprobado por Alfonso el 1 dic)
- Los diseños de `tattoos/designs*.py` (nudos matemáticos) quedan retirados: Alfonso, 27 nov: «o hacemos nudos vikingos de verdad, o lo que sale ahora no me gusta».
- Método nuevo: cada tatuaje parte de un objeto real de la época vikinga, dibujado en un grabado de dominio público (siglo XIX), pasado a línea limpia con `tattoos/trace.py` (potrace) y, cuando hace falta, compuesto con elementos del mismo estilo (p. ej. la bestia de Skaill encerrada en una cinta Mammen de doble contorno con bolitas = «Fenrir atado»). Los dibujos modernos de Wikipedia con licencia «compartir igual» NO valen (el pack es de pago).
- Reglas de estilo (Gelmir/Markussen): Borre = cadenas de círculos y rombos muy apretadas; Jelling/Mammen = animal-cinta de perfil con ojo almendrado, pliegue del labio, espiral en la cadera, bolitas; Urnes = gran bestia + serpientes finas (dos grosores), bucles en 8, entrelazado abierto. Siempre por encima/por debajo alterno.
- Primeros dos aprobados: «Fenrir atado» (broche de Skaill, Orcadas, c. 950, grabado de J. Anderson 1883) y el hacha de Mammen (Dinamarca, c. 970, mismo libro). Archivos fuera del repo (producto de pago).
- Fuentes de grabados: J. Anderson, *Scotland in Pagan Times* (1883); A. Bugge (1905, figuras tras Wimmer); G. Stephens (1884). Wikimedia limita mucho las descargas: bajar de pocos en pocos desde el ordenador de Alfonso.
- Referencia de estilo (5 dic, Alfonso): @hardardottir.art (Íris Harðardóttir, Islandia, 120 mil seguidores, escudos pintados a mano alzada). Lo que se aprende: jerarquía de grosores (cuerpo del animal ancho, zarcillos finos), relleno denso sin huecos vacíos, composición circular alrededor de un centro (el umbo del escudo) y animales grandes de perfil con bucles abiertos (mezcla libre de Ringerike/Urnes). Solo como referencia: sus diseños no se copian; los nuestros siguen saliendo de objetos reales.
- Pendiente: opción 2 (IA guiada por estas reglas) para comparar, cuando Alfonso pase un token de Hugging Face.

## Lo que se aplica de coreyhaines31/marketingskills (1 dic; Alfonso: «aplica lo que consideres útil»)
Fuente: skill `social` y su `references/short-form-video.md` (MIT). Son reglas prácticas de creadores, no normas de las plataformas: se contrastan con nuestros datos.
1. **Frecuencia por etapas.** Solo se sube la frecuencia en una red cuando la mayoría de los vídeos pasan un mínimo de vistas (para TikTok, el que use la revisión: hoy ~200 es la base; la guía habla de ~1.000). Si una cuenta no pasa de unos cientos durante una semana, se cambia el formato antes de publicar más. Se aplica en la decisión del 6 dic sobre los Shorts de las 21:00.
2. **Calentar TikTok (lo hace Alfonso desde el 1 dic):** 15 min al día en la cuenta viendo, dando me gusta, siguiendo y comentando vídeos de mitología nórdica y vikingos, para que TikTok aprenda a qué público va la cuenta (el 17 nov el público era general, no de mitología).
3. **Formato ganador + 1 de cada 5 de prueba.** Cuando un formato funcione (hoy: historia real con debate, Birka; Hávamál), que sea la mayoría, y 1 de cada 5 publicaciones prueba algo nuevo.
4. **Registro de pruebas** a las 48 h (vistas, tiempo medio, comentarios, seguidores del día): va en el informe del domingo.
5. **Textos sin rastro de IA** (pies, primeros comentarios, respuestas a comentarios). No usar: «It's not X, it's Y»; listas de negaciones («No X, no Y»); preguntas que se responden solas («The result? …»); frases hechas («Unlock», «Here's the thing»); rayas (—) en los textos; una frase por línea en todo el texto; cebos («Agree?», «Thoughts?»). Terminar en el dato o en una pregunta de verdad.
6. **Las tres capas del gancho en el primer segundo:** imagen + voz + texto a la vez (ya lo hace `hook.py` en los vídeos con voz).
7. **Aplicado ya (1 dic):** los Ep. 8 y 9 terminan en la pregunta (cortado el cierre «This chapter, as a tattoo» con los diseños retirados; vídeos `*_notat.mp4`, 47,9 s y 44,8 s), sin la frase del tatuaje en los textos y con `#vikings` en vez de `#vikingtattoo`. El carrusel del tatuaje del Ep. 7 (4 dic) pasa a borrador. **Desde el Ep. 10, la saga no lleva `nr.TattooEnd`** hasta que haya diseño nuevo del capítulo con objetos reales (ver «Tatuajes con objetos vikingos reales»); el vídeo acaba en la pregunta.

## Estilo mapa de batalla (aprobado por Alfonso el 29 dic 2026 para TikTok, 21:00)
- Condición de Alfonso: fiel a la fuente. Sin bajas ni cifras inventadas; si la fuente no da número, se escribe lo que dice («all the frost giants»). Se nombran los dioses y monstruos que luchan.
- Uso: `cd engine && python3 battle.py <ragnarok|paris|hild> salida.mp4` (unos 90 s); con `salida.jpg t1 t2 …` saca fotogramas para revisar. Cada batalla es un módulo `battle_<nombre>.py`. Lo que sigue describe la primera prueba.
- Motor `engine/battle.py`: el mito o la batalla vista desde arriba, miles de soldados, contadores de tropas arriba y una frase por fase abajo. Sin narrador, con música nuestra y efectos. Primer vídeo: Ragnarök (17 s).
- Es 2D: unos 50 s de cálculo por vídeo, frente a los 55-72 min de los monstruos en 3D.
- Cifras: solo las que da una fuente, citada en pantalla; si no la hay, «NO COUNT». Las bajas se rotulan como simuladas.
- 432.000 sale de 540 puertas x 800 guerreros (Grímnismál 23) contando cientos de 100; con el ciento largo de 120 son 614.400.
- Referencias que mandó Alfonso: instagram.com/reel/DhYBjxxskAJ (batalla en mapa) y instagram.com/reel/DhamC9Zh3cH (castillo en 3D explicado por pasos). No usar música de películas como hace la primera.
