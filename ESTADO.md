# Nordic Reign · estado y traspaso (16 nov 2026)

Léelo entero antes de trabajar. La fuente de verdad del día a día es `PLAYBOOK.md` del repositorio.

## Dónde está todo
- Repositorio público: https://github.com/alfonsogervascastro/nordic-reign-media (clonar; contiene motor de vídeo, PLAYBOOK, vídeos publicados, métricas). Commits con usuario "Claude <noreply@anthropic.com>".
- `PLAYBOOK.md`: series, plantilla de vídeo (checklist obligatorio), reglas de rigor, voz, imágenes, cómo programar en Metricool, registro de publicaciones, pendientes.
- `engine/`: motor (nr.py, narrate.py = voz Kokoro, scenes.py) y un script por vídeo (v01…v18). `tattoos/`: motor de nudos, designs.py, designs_saga.py, make_pack.py.
- `metrics/`: informes (último: 2026-11-10.md).
- Tarea programada `trig_017Znei3Nj9dwixTMzMs9WhE`: domingos 10:56 (Madrid), sigue el PLAYBOOK. 8 y 15 nov: solo métricas. 22 nov: produce la semana 24–30.
- Metricool: brand id 7741806, zona Europe/Madrid. TikTok exige `tiktokData.title`. Máx. 5 hashtags. Portada propia con `videoThumbnailUrl` (`engine/covers.py`), primer comentario con `firstCommentText`, historia diaria de IG a las 18:30 (ver PLAYBOOK, «Cómo producir y programar», pasos 7–9).

## Cosas que NO están en el repo (a propósito o por tamaño)
- `tattoos/out/` y `tattoos/pack/` (el producto de pago; repo público). Se regeneran: `python3 tattoos/designs.py …`, `designs_saga.py epNN`, `make_pack.py`.
- Modelo de voz Kokoro (`engine/kokoro/`): se descarga de las releases de GitHub `thewh1teagle/kokoro-onnx` (ver PLAYBOOK). Voz fija: `am_michael` («voz 6», elegida por Alfonso).
- Token de Hugging Face: nunca se guarda. Para mejorar diseños con IA, Alfonso pega uno nuevo.

## Estado
- Programado en IG + YouTube + TikTok a las 19:00 hasta el lunes 23 nov (el 10 nov solo IG + TikTok por el límite de Metricool).
- The Norse Saga publicada/programada hasta el Ep. 5 (con voz y cierre de tatuaje). Siguiente: Ep. 6 «Nine Nights» (miér. 25).
- Pack de tatuajes: 23 diseños + PDF de 49 páginas + ZIP de plantillas, generados el 10 nov y copiados a `C:\Nordic Reign\pack\`. Recomendación: Etsy a 12 € (lanzamiento 9 €); ficha, etiquetas y escenarios en `C:\Nordic Reign\pack-tatuajes-venta.md`. Alfonso abre la tienda (Claude no puede crear cuentas) y consulta con gestor el alta/IVA.
- Música: canciones regeneradas con Suno de pago y distribuidas con DistroKid (Spotify, YouTube, Instagram…). En el repo solo fragmentos de 75 s (`audio/`; repo público). Originales, MP3, instrumentales y letras (`letras.md`) en `C:\Nordic Reign\` del ordenador de Alfonso. Suno Pro: quedan pocas descargas hasta el 8 dic.
- Promoción musical (10 nov): Spotify for Artists reclamado (artista `https://open.spotify.com/artist/1l2zYowyNGlt8cwvcjT7vN`). Página con todas las plataformas: `https://distrokid.com/hyperfollow/nordicreign/before-the-end-begins-2` (en enlaces del canal de YouTube; Alfonso la pone en IG desde el móvil; TikTok no permite enlace hasta 1.000 seguidores). Letras de las 9 canciones subidas en DistroKid (plan gratis: Apple, YouTube, Google, Amazon, Deezer, Shazam; Spotify/IG necesitarían Lyric Blaster, 18,99 €/año). Errata de la pista 7 corregida a «Hall of Illusions» (pendiente de aprobación de DistroKid). Content ID / Social Media Pack de DistroKid: no contratado. Cuenta de artista de TikTok: solicitada por Alfonso. Canal oficial de artista de YouTube: falta un vídeo normal (no Short) subido por él → lyric video.

## Revisión del 10 nov (noche)
- La tarea del domingo 8 FALLÓ por límite de uso de la cuenta (el informe de métricas se hizo a mano). Prompt de la tarea `trig_017Znei3Nj9dwixTMzMs9WhE` actualizado el 10 nov: lee ESTADO + PLAYBOOK, respeta los domingos «solo métricas», produce vídeo diario + 2 carruseles + reel de audio oficial + noticias mensuales, y verifica «un vídeo a las 19:00 más extras a las 13:00».
- Comprobaciones de respaldo programadas en esta conversación: 15 nov 13:30 (métricas) y 22 nov 14:00 (producción 24–30 nov). Recordatorios: 13 nov 19:30 (Canal Oficial de Artista) y 9 dic (instrumentales).
- Clon limpio probado: carousel.py, designs.py y v19 funcionan siguiendo el PLAYBOOK. Textos de tatuaje para carruseles de los Ep. 2–7 listos; carruseles Ep. 6 y 7 ya generados.
- Lyric video de Odin's Sacrifice: `engine/lyric_odins_sacrifice.py`; MP4 y textos en `C:\Nordic Reign\videos\` para que Alfonso lo suba (programado el 27 nov, antes del Ep. 7).

## 10 nov (cierre)
- Competidores en Metricool. Instagram: The Viking Chronicles, Runar, Viking History, Viking Spirits, SAGASTAD, Wardruna, Amon Amarth. YouTube (máx. 10): Jackson Crawford, Arith Härger, Nordic Mythology Podcast, North Mythology. Metricool no permite competidores de TikTok.
- Lyric videos listos en `C:\Nordic Reign\videos\` (MP4 + textos para YouTube): Odin's Sacrifice (programar para el 27 nov) e Inside the Lie (para el 4 dic). Scripts: `engine/lyric_*.py`; los tiempos por palabra salen de Suno (`aligned_lyrics`, con la sesión de Alfonso en Chrome).
- Fotos de la ficha de Etsy (10, 3000×2250, con marca de agua) en `C:\Nordic Reign\pack\etsy\`; script `tattoos/etsy_images.py`.
- Orden oficial del álbum anotado en el PLAYBOOK («Música»); `letras.md` reordenado según el álbum.

## Métricas (4–9 nov, 6 vídeos)
- TikTok ≈2.040 vistas, YouTube ≈914, Instagram ≈341.
- Lo que mejor funciona: palabras/etimología en TikTok y YouTube (916 y 636); en Instagram, la saga con voz y pintura (Ep. 1: 137 vistas, 6 likes, 3 guardados). Solo texto se hunde en Instagram.
- En Instagram el 55 % se va antes de 3 s → desde el 10 nov el gancho se ve en el fotograma 0.

## Decisiones tomadas
- Publicar en las 3 redes; Alfonso contrata Metricool Starter mensual (20 €/mes + IVA). El gratis solo permite 20 publicaciones/mes y cada red cuenta aparte.
- Voz en la saga y en Hávamál, marcadas como IA en las tres redes.
- Figuras solo en pinturas de dominio público; el código solo dibuja ambiente. Alfonso responde los comentarios.

- 10 nov (tarde): vídeos sin voz del 12–23 nov con canción (`*_m.mp4`); extras programados: carrusel tatuaje Ep. 2 (13 nov 13:00), reel «Pause to find your rune» (15 nov 13:00), carrusel «5 things Vikings never did» (18 nov 13:00). Carruseles añadidos como serie fija en el PLAYBOOK. Lyric video de Nine Days Below hecho (`engine/lyric_nine_days_below.py`; MP4 en `C:\Nordic Reign\videos\` con título y descripción en `youtube-nine-days-below.txt`). Bio y cabecera de Spotify en `C:\Nordic Reign\spotify\`, pendientes de su OK. Recordatorio programado el 9 dic para sacar las 6 instrumentales restantes.
- 10 nov (noche), tras analizar competidores: (1) viernes alternos **REAL VIKINGS** (persona o tumba real con su fuente; primera el viernes 27 nov) y **MYTH vs HISTORY** (vuelve el 4 dic), con banco de temas en el PLAYBOOK; (2) carrusel «Were Vikings tattooed?» (Ibn Fadlan 922, «posible, no probado», cierra con los diseños de la saga) programado el **sábado 21 nov 13:00** en IG + TikTok (`python3 carousel.py tattooed`); (3) regla del PLAYBOOK: vídeos, textos y última diapositiva terminan con pregunta de opinión o identidad, no de examen.
- 10 nov (noche), horas: desde el 16 nov, YouTube Shorts a las 16:00 en publicación aparte, Instagram + TikTok a las 18:00; carruseles y extras a las 12:00 entre semana y 10:00 en fin de semana (ya cambiados los del 13, 15, 18 y 21). Línea base 11–15 nov a las 19:00; decidir el 6 dic. Textos de las runas 2 y 3 cambiados a pregunta de opinión. Facebook: Alfonso dice que NO se publica allí. **TikTok: cuenta de artista APROBADA (11 nov, 0:16)** — pestaña de música y etiqueta de artista activas. SmartLink creado (10 nov): **https://t.mtrbio.com/nordicreign** (fondo oscuro, botones dorados: álbum en HyperFollow y Spotify; iconos TikTok, Instagram, YouTube; el botón de YouTube se quitó el 11 nov por estar repetido con el icono). Falta que Alfonso lo ponga en la bio de Instagram y TikTok. Cuando haya tienda de Etsy: añadir botón «Tattoo designs» al SmartLink (Metricool → SmartLinks) y montar Pinterest con los diseños.
- 11 nov: **semana del 24 al 30 producida y programada** (17 publicaciones verificadas: nombre FREYA con IG en aviso al móvil para elegir canción oficial; Ep. 6 Nine Nights y Ep. 7 ojo + cuervos con voz e instrumentales; «rune» = secreto; REAL VIKINGS Birka Bj 581; Hávamál 47 con voz; Ansuz; carruseles Vinland (25) y tatuaje Ep. 6 (27)). Todo programado hasta el **lunes 7 dic** (semana 1–7 dic producida también el 11 nov: INGRID, Ep. 8 hidromiel, Óðinn = furia, berserkers, Ep. 9 muralla, Hávamál 1, Raidho; carruseles grafitis vikingos y tatuaje Ep. 7). Domingos 15 y 22: solo métricas; domingo 29: métricas + carrusel de noticias del 1 dic; domingo 6 dic: semana 8–14 dic. Nuevas pinturas de dominio público (Engels, Stolpe, Winge, Doepler, E. Boyd Smith) y `engine/lyric_video.py` genérico para los 7 lyric videos que faltan: **pendientes de que el ordenador de Alfonso esté enlazado** (hacen falta los WAV y los tiempos de Suno vía Chrome). TikTok: el Prólogo (0 vistas en 6 días) y Fehu (0) no se distribuyeron; motivo desconocido.

## Pendiente de Alfonso
1. ✔ Metricool Starter activo (10 nov, prueba de 30 días con código; luego 24,20 €/mes con IVA). Página de Facebook «Nordic Reign» creada (id 61596413761887) y conectada; Instagram conectado a Metricool vía Facebook. Competidores añadidos: The Viking Chronicles (144K) y Runar (78K). Audio oficial de IG vía Metricool: las canciones de Nordic Reign NO aparecen en el catálogo de la API (probado 10 nov; «Nordic Reign» devolvió otra canción → nunca buscar por artista sin comprobar `displayArtist`). Se sigue con el audio incrustado.
1b. ✔ Lyric video de Nine Days Below subido por Alfonso: https://youtu.be/MYLzjeOEj0k. El formulario del Canal Oficial de Artista en DistroKid aún no aparecía el 10 nov (falta que DistroKid detecte el lanzamiento en YouTube); recordatorio programado el 13 nov 19:30 para volver a intentarlo.
1c. ✔ Spotify for Artists (10 nov): bio, cabecera (tarda hasta 72 h) y enlaces a Instagram, Facebook y TikTok publicados.
1d. ✔ Instagram: enlace HyperFollow en la bio y Nine Days Below como música del perfil (hecho por Alfonso). Sus canciones salen en la app con la cuenta de Empresa.
1e. Pendiente (cuando Alfonso quiera): tienda de Etsy y gestor; TikTok artist account (en revisión).
2. ✔ Canciones (10 nov): fragmentos de 75 s en `audio/`; instrumentales Ep. 6, 7 y 9; Content ID no contratado (no hace falta lista blanca). Queda: ¿Instagram conectado a una página de Facebook? (para poner su canción oficial en los Reels vía Metricool).
3. ✔ Propuesta de mejoras aprobada el 10 nov («tira con todo»): reel de runas y carruseles hechos; falta el resumen mensual de noticias (1 dic) y lo de «más adelante».
4. Pasar más cuentas de referencia.

## Propuesta (aprobada el 10 nov) (tras analizar runar.hall y thevikingchronicles)
- Reel de prueba «Pause and find your rune» (24 runas pasando rápido, nombre y significado literal; Perthro = «meaning unknown»), publicación extra.
- 2 carruseles por semana en Instagram y TikTok (Myth vs History y el tatuaje del capítulo con su historia).
- Resumen mensual de noticias vikingas, el primero el 1 de dic.
- Más adelante: colaboraciones (a partir de 1–2 mil seguidores), página de enlaces de Metricool en la bio, destacados (Tatuajes, Saga, Música), categoría «Artista», newsletter.
- Cuando Starter esté activo: añadir como competidores en Metricool runar.hall, thevikingchronicles y las que pase Alfonso.

## 15 nov (tarea del domingo, solo métricas)
- Informe en `metrics/2026-11-15.md`. Seguidores: IG 56, TikTok 2, YouTube 1 (las tres por debajo del escenario pesimista del mes 1; IG cerca). Vistas 8–14 nov: IG 577, TikTok 1.502, YouTube 1.417 (YouTube solo hasta el 12; Metricool va con retraso).
- Mejores: Words «window, sky, egg» (YouTube 625), Saga Ep. 2 (IG 149), Tolkien (IG 123). Peores: carrusel tatuaje Ep. 2 (IG 8, TikTok 1), Fehu en TikTok (2), cuernos en IG (11).
- **Problema:** TikTok da ~250 vistas a cada vídeo y no empuja más (7 de 8 vídeos entre 235 y 275); Fehu y el Prólogo no se distribuyeron. Pedir a Alfonso que mire la retención en la app de TikTok.
- Línea base de horas (11–14 nov a las 19:00): mediana IG 106, TikTok 248; YouTube pendiente de datos. `getBestTimeToPostByNetwork` sin cambios (TikTok 10/12/18 h, YouTube 16 h, IG sin datos).
- Verificado con `getScheduledPosts`: 16–22 nov completo (cada día YouTube 16:00 + IG/TikTok 18:00; carruseles 18 nov 12:00 y 21 nov 10:00; nada en Facebook). Extra «Pause to find your rune» publicado hoy a las 10:00 en las tres redes; Hávamál 76 pendiente a las 19:00.
- Siguiente: 22 nov solo métricas (comparar horas); 29 nov métricas + carrusel de noticias del 1 dic; 6 dic fijar horas y producir 8–14 dic.

## 16 nov (Alfonso vuelve de vacaciones)
- **Revisión de resultados:** vistas totales IG ≈1.060, TikTok ≈3.800 (atascado en ~250 por vídeo), YouTube ≈1.580. Seguidores: IG 56, TikTok 2, YouTube 1. Tasa de salto en IG 53–71 %. Mejor serie: Words from the North (media ≈940). El carrusel fracasó (9 vistas). Prólogo y Fehu: 0–2 vistas en TikTok (Alfonso lo confirma con capturas; no hay aviso de infracción).
- **Competidores nuevos** (IA, misma idea): ancient.chapters (16 seguidores, sigue el mismo orden de la saga con imágenes de IA) y whispers.of.yggdrasil (60, frases motivacionales). Alfonso: «Me parece bien» añadirlos en Metricool → pendiente, necesita Chrome.
- **Herramientas evaluadas:** Lemo Opuscar sí, para piezas especiales (necesita ffmpeg 7; el contenedor tiene 6.1, instalar binario estático). SkillSpector útil; Ponytail menor; FreeLLMAPI y Agent Reach no.
- **Mejoras aprobadas («Ponte a ello pues», puntos 1, 2 y 5) — HECHAS el 16 nov:**
  1. Portadas propias para todos los reels IG + TikTok del 16 nov al 7 dic (`engine/covers.py`, `AAAA-MM/covers/`), subidas con `videoThumbnailUrl`.
  2. Historia diaria de Instagram a las 18:30 del 16 nov al 7 dic (22 historias, imagen `<fecha>_story.jpg` con «NEW TODAY / Watch it on our profile»).
  5. Primer comentario automático en todas las publicaciones IG + TikTok del 16 nov al 7 dic (plantillas en el PLAYBOOK).
- Los demás puntos propuestos quedan para Alfonso o para cuando haya ordenador: fijar 3 publicaciones en IG y TikTok; nueva bio (propuesta: «Norse myths & Viking history, from the original sources. / Real 19th-century art. Our own Viking metal. / The Norse Saga starts here ↓»); SmartLink en las bios; responder comentarios en la primera hora; listas de reproducción de YouTube (The Norse Saga, Runes, Words from the North) y recopilatorio «Episodes 1–5» (necesitan Chrome); posible colaboración con whispers.of.yggdrasil.
- **Lyric videos: HECHOS los 7 (16 nov)** sin Suno: tiempos sacados del audio (separación de voz + reconocimiento, `engine/align/`; ver PLAYBOOK). Están en `C:\Nordic Reign\videos\` con su `youtube-<slug>.txt` (fecha sugerida: el día antes de cada episodio). Los sube Alfonso.
- **Navegador (16 nov):** Chrome no conectado (Alfonso en el móvil) y el navegador de la app de Claude sin sesión en Instagram, Metricool ni YouTube. Competidores ancient.chapters y whispers.of.yggdrasil AÑADIDOS en Metricool (16 nov, 22:20). Bio de Instagram CAMBIADA (16 nov). Fijar publicaciones: no se puede desde la web, lo hace Alfonso en el móvil (Tolkien, nombre en runas, Prólogo). Bio de TikTok CAMBIADA (17 nov): «Norse myths & Viking history from the original sources. Saga starts here ↓» (TikTok no deja enlace hasta 1.000 seguidores). listas de YouTube y comprobar el Canal Oficial de Artista en DistroKid.
- Posible mejora: la separación de voz también saca instrumentales de todas las canciones sin gastar descargas de Suno (calidad algo menor que los stems de Suno); útil para el Ep. 10 (Born in the Dark) que se produce el 6 dic.

## Público por país (16 nov)
- Alfonso: «donde veas que tiene más cabida». Objetivo: angloparlantes (EE. UU., Reino Unido) + Norte de Europa (países nórdicos, Alemania). Noruega sola es demasiado pequeña.
- **Datos reales (TikTok Studio, 17 nov, últimos 7 días, 1.400 espectadores):** Alemania 21,3 %, Reino Unido 10,1 %, Hungría 8,5 %, España 7,6 %, Rumanía 5,8 %, Países Bajos 5,3 %, Polonia 4,5 %, Austria 3,6 %, Noruega 2,8 %, Irlanda 2,8 %. 61 % hombres; 85 % entre 18 y 34. **La hipótesis de «solo España» era falsa**: TikTok ya reparte por toda Europa. El problema es otro: los espectadores son público general (ven a Ibai, McDonald's, Burger King), no gente de mitología, y se van pronto. Estados Unidos no aparece (TikTok separa Europa y EE. UU.). Actividad máxima: 0–1 h.
- Instagram sigue sin dar países (necesita 100 seguidores).
- Palancas propuestas: (1) idioma del vídeo = inglés en YouTube Studio; (2) prueba de TikTok a las 01:00 de Madrid (19:00 Nueva York) a decidir el 6 dic con las horas; (3) promoción pequeña de un reel en Instagram dirigida a EE. UU./Reino Unido/nórdicos (decisión y dinero de Alfonso).

## YouTube (17 nov)
- Creadas 3 listas públicas: «The Norse Saga: All Episodes in Order» (orden: más antiguo primero; Prólogo, Ep. 1–3), «Runes: the Elder Futhark, One by One» (Fehu, Uruz, runa por fecha, nombre en runas) y «Words from the North: Old Norse in Your Language» (semana, Old Norse diario, Tolkien). Ya existían «Nordic Reign» (3 lyric videos) y una privada antigua.
- Metricool no permite elegir lista al programar: los Shorts nuevos hay que añadirlos a mano (YouTube Studio → Contenido → Shorts → marcar → «Añadir a lista»). Hacerlo cada domingo con Chrome.
- Los 7 lyric videos nuevos aún no están subidos (los sube Alfonso). Cuando estén, añadirlos a la lista «Nordic Reign».

- Canal Oficial de Artista de YouTube: **solicitado el 17 nov** vía DistroKid (artista Nordic Reign → canal @nordic-reign). DistroKid confirma «submitted to YouTube»; YouTube avisará por correo (de unos días a 6 semanas). Unirá el canal «Nordic Reign - Topic» (creado solo por la distribución) con @nordic-reign. Es irreversible.

## 17 nov
- **TikToks a cero:** Prólogo (0), Fehu (2), carrusel de tatuaje del 13 nov (1), «Pause the video» del 15 nov (1); el resto ronda 235–275 (y 857–916 los dos primeros). En TikTok Studio web no aparece ningún aviso (las estadísticas solo dicen que se marcharon en el segundo 2). Hay que mirarlo en la app del móvil (vídeo → ··· → Estadísticas): si pone «no apto para el feed Para ti», pedir revisión. Pedido a Alfonso.
- **Recopilatorio YouTube** (16:9, `engine/compilation.py`): «The Norse Saga: Prologue and Episodes 1–5», 3:55 con capítulos, programado en Metricool para el **domingo 22 nov a las 12:00** (solo YouTube, vídeo normal). Archivo: `2026-11/2026-11-22_saga_compilation_prologue-ep05.mp4`. Añadirlo a la lista «The Norse Saga» cuando se publique.
- **Instrumentales HECHAS** de las 6 canciones con voz (separando la voz): `audio/<slug>_inst.mp3` (fragmentos) y `C:\Nordic Reign\mp3\instrumental\` (enteras). El recordatorio del 9 dic queda como opcional (stems oficiales de Suno).
- Alfonso pagará Metricool cuando acabe la prueba (no hace falta comparar opciones).
- **Lyric videos en YouTube (17 nov):** Alfonso subió y programó los 9 que faltaban (16:00): Odin's Sacrifice 27 nov, Inside the Lie 4 dic, Born in the Dark 8 dic, Forge 15 dic, Bride 18 dic, Hall 22 dic, Thunder 25 dic, Chains 5 ene, Before the End Begins (Visualizer) 8 ene. Lista «Nordic Reign». Uso de IA = «Sí» (YouTube ahora pide declararlo cuando la música hecha con IA es lo principal del vídeo). Remezcla de Shorts: solo audio.

## 20 nov
- Týr («This god's name just means god», Words from the North) = mejor reel de IG: 457 vistas en 1 día, 17 me gusta. IG 64 seguidores (+7 en la semana).
- Ep. 4 en IG: 3 espectadores en 2 días (en YouTube 151, en TikTok 228). Estado de la cuenta de IG limpio (sin límites de recomendación). Causa desconocida; por precaución, **evitar cuadros con desnudos en Instagram** (anotado en el PLAYBOOK).
- Publicaciones fijadas por Alfonso. Carruseles: se dejan también en TikTok de momento. Nada más que cambiar hasta revisar la semana del 24 al 30.

## 21 nov
- Reescalados con Real-ESRGAN los 16 cuadros de menos de 1.500 px (originales en images/original/).
- Voz de la cuenta: nunca «we/our/us». Cambiado en todo lo programado hasta el 7 dic (textos, primeros comentarios, 17 historias, 4 carruseles, vídeo de Birka), en las descripciones de YouTube (4 Shorts publicados y 10 vídeos con letra) y en 4 pies de foto de IG. No se puede cambiar: pies de TikTok ya publicados y primeros comentarios ya publicados.
- Comentario de @fakehistoryhunter en el vídeo del baño: respuesta propuesta y regla de rigor nueva (no suavizar fuentes).
- 3D (NR_PARALLAX): DESCARTADO. Alfonso vio el test x3: en Thor se nota poco y en Týr no aporta. El código se queda en el repo sin usar.
- Tarde del 21 nov («tira con todo»): gancho nuevo (`engine/hook.py`) en los 8 vídeos del 22 al 30 nov (todo menos FREYA), sustituido en IG/TikTok y YouTube; 8 reels de prueba de IG con gancho-pregunta a las 21:00 (22–30 nov); vídeo de corrección del baño: descartado por Alfonso (queda en borrador en Metricool, no se publica; él ya respondió el comentario). Reglas nuevas en el PLAYBOOK («Cambios del 21 nov»). Comparar A/B el domingo 29.

## 22 nov (tarea del domingo, solo métricas)
- Informe en `metrics/2026-11-22.md`. Seguidores: IG 66 (+10), TikTok 3, YouTube 5 (+4). Vistas de la cuenta en IG 1.114 (+84 % sobre la semana anterior). Týr = mejor reel de la cuenta (IG 470, salto 45 %, +5 seguidores ese día; YouTube 485).
- Horas (vs. línea base 11–15 nov): TikTok igual (~240, la hora no es el problema); YouTube 16:00 con señal positiva en la saga (Ep. 4 201 vs Ep. 2–3 59–76); Instagram sin conclusión (manda la serie). Base de YouTube completada (mediana 365, inflada por Tolkien y cuernos). `getBestTimeToPostByNetwork` sin cambios. Se decide el 6 dic.
- Portadas / primer comentario / historias: salto medio en IG 65 % → 58 %, pero se explica por los temas (Týr, Ep. 5). El «1 comentario» por reel es casi seguro el nuestro. Visitas al perfil: Metricool ya no las da. Historias: Alfonso confirma en la app 1–2 vistas por historia y 1 «me gusta» en total; la del 20 nov falló en Metricool (error de Instagram «media cannot be found») y no salió.
- Nuevos fallos en TikTok: SIGRID (2 vistas) y las 24 runas (1) tampoco se distribuyeron; los dos carruseles, 10 y 24.
- Verificado 22–30 nov con `getScheduledPosts`: completo y nada en Facebook (detalle en el informe).
- Siguiente: domingo 29 nov, métricas + comparación A/B de ganchos + carrusel de noticias del 1 dic 12:00.

## 23 nov
- Historias diarias: se mantienen (Alfonso: «que siga») aunque tengan 1–2 vistas.
- Destacados: hechos portadas e historias de presentación para 6 destacados (SAGA, RUNES, WORDS, HISTORY, HÁVAMÁL, MUSIC) en `highlights/` (`engine/highlights.py`). Los monta Alfonso desde el móvil; ver PLAYBOOK paso 9b.

## 24 nov
- Primeros datos del gancho nuevo en IG (misma serie, semana anterior): Hávamál 111→138 vistas, salto 65→55 %, 6,4→8,5 s, 4 comentarios; runas 30→117 vistas, salto 68→61 %. TikTok sigue en ~190–240. IG 69 seguidores (+12 en 7 días).
- Reels de prueba: requieren 200 seguidores; en pausa (borradores 25–30 nov).
- FREYA en IG (publicación manual por aviso) no llegó a salir: republicado a las 20:52 en automático. INGRID (1 dic) pasado a automático. Ya no se usan avisos al móvil.
- Competidores de IG añadidos en Metricool (24 nov): einarrs_journey, deonildo_p_brito, norsedream, dyrs_hjarta_art (Gloria Notarangelo), gelmirproject. Total 13. Análisis en `metrics/competidores-2026-11-24.md`.
- Alfonso aprobó 4 de las 5 propuestas (no las colaboraciones). Hecho el mismo día:
  - Subtítulos palabra a palabra en los vídeos con voz (`narrate.render_voiced(..., cards=cards)`, tiempos con Parakeet). Rehechos con subtítulos los vídeos con voz ya programados: saga 6, 7, 8 y 9, Hávamál 47 y 1 (`*_voz_cap.mp4`; los de 25–29 nov con el gancho de `hook.py`).
  - TikTok separado de Instagram en todo lo programado del 25 nov al 7 dic: 16 publicaciones nuevas solo TikTok con 10 hashtags; las de Instagram se quedan con 5.
  - Serie SHOW vs SAGAS desde el martes 8 dic (sustituye a los nombres en runas), con banco de temas en el PLAYBOOK.
  - Clip musical semanal: Alfonso no quiere cuadros de fondo; pendiente de que elija el visual entre las opciones propuestas.
  - Verificado con `getScheduledPosts` (25 nov, 8:00): del 25 nov al 7 dic, cada vídeo tiene YouTube 16:00, Instagram 18:00 y TikTok 18:00 por separado (TikTok con 10 hashtags); los vídeos con voz llevan la versión con subtítulos; nada en Facebook. Los vídeos con voz del 1–7 dic llevan subtítulos pero no el gancho nuevo de `hook.py`.

## 25 nov
- Gancho nuevo (`hook.py`) puesto también en los 7 vídeos del 1 al 7 dic (`2026-12/*_hA.mp4`) y cambiados en Instagram, TikTok y YouTube (21 publicaciones). Ganchos: INGRID y Raidho con su propia tarjeta de runas; Ep. 8 con el fotograma de Odín y las gotas de hidromiel; Odín = furia y Hávamál 1 con von Rosen; berserkers con el Thor de Winge (sin desnudos); Ep. 9 con Bagge.
- Clip de estribillo: Alfonso elige historia + vídeo real (ideas 4 y 5). Prueba hecha con The Bride in Thunder (`engine/chorus_bride.py`, 23 s, vídeo de tormentas de Wikimedia Commons en `C:\Nordic Reign\stock\`). Aprobado tras dos cambios (vídeo de fondo hasta el final; nada de tomas grabadas a mano: tomas firmes en 4K de las Lofoten). Programado el jueves 26 nov 12:00 en IG y TikTok (publicaciones separadas). Desde ahí, uno cada jueves 12:00 con el estribillo de otra canción y vídeo relacionado con la letra; plan en el PLAYBOOK. Siguiente: Inside the Lie, 3 dic (enseñárselo a Alfonso antes de programar).
- 25 nov (tarde): Alfonso: en el Ep. 6 la música estaba alta y no se entendía la voz. Nueva mezcla en `narrate.py` (ver PLAYBOOK, «Cambios del 25 nov (tarde)»). Remezclados y cambiados en IG, TikTok y YouTube los 5 vídeos con voz que quedan hasta el 6 dic (Ep. 7, Hávamál 47, Ep. 8, Ep. 9, Hávamál 1; 15 publicaciones). El Ep. 6 ya estaba publicado y no se puede cambiar.

## 26 nov
- Alfonso pregunta por subir 3–4 vídeos al día. Respuesta: no todavía; prueba de 2 al día en TikTok y YouTube. Él pide empezar ya la semana del 30 nov. Hecho: 7 cortes de la saga (`2026-12/teasers/`) programados del 30 nov al 6 dic a las 21:00 en TikTok y YouTube (14 publicaciones). Episodios 3 y 5 re-renderizados con subtítulos y mezcla nueva para poder cortarlos. Criterio de decisión en el PLAYBOOK; se mide el domingo 6 dic.
- 27 nov (madrugada): Alfonso rechaza los cortes («no hay nada de calidad»: imagen que no va con la voz, texto sin leer entero). Rehechos los 7 como piezas propias (`engine/short.py`, `2026-12/shorts/`), con otros temas donde hacía falta (Gleipnir y Sleipnir en lugar de Gullveig y la hidromiel, por falta de imágenes que enseñen lo que se dice). Las 14 publicaciones de las 21:00 (30 nov–6 dic) están actualizadas con los vídeos nuevos pero en BORRADOR: no sale ninguna sin su OK.


## 29 nov (tarea del domingo: métricas + noticias)
- **Noticias de noviembre HECHAS y programadas** para el martes 1 dic 12:00 (Instagram REEL con portada y primer comentario, TikTok con 10 hashtags y portada, YouTube Short; tres publicaciones). 29,5 s, gancho de `hook.py` («A king may have held this»), música Forge of Svartalfheim a −14 LUFS. Cuatro noticias con fuente: tumba vikinga de c. 900 en la Isla de Man (Manx National Heritage, 10 nov), moneda de Olaf Haraldsson del tesoro de Mørstad (Museo de Historia Cultural de Oslo, expuesta desde el 20 nov), túmulo probablemente de la Edad del Bronce bajo el barco de Grønhaug (Univ. de Stavanger, 13 nov) y ADN antiguo en Nature (4 nov: migración del norte de Alemania a Dinamarca y Suecia c. 400–500). Sin fotos de los hallazgos: objetos dibujados por código. Script `engine/v35_news_nov.py`.
- Informe en `metrics/2026-11-29.md`. Seguidores: IG 72 (+6), TikTok 5 (+2), YouTube 8 (+3). Mejores: Hávamál 55 (950 en las tres redes), Thurisaz (803), Birka (salto en IG del 30 %, el mejor de la cuenta; 7 comentarios en TikTok). Peores: carrusel de Vinland (32), FREYA en TikTok (24), carrusel del tatuaje Ep. 6 en IG (16; en TikTok 206).
- Gancho nuevo: mejora ligera en IG (salto 64 → 60 %, 6,7 → 7,5 s), no concluyente; en TikTok nada (~200). Horas: sin efecto en IG/TikTok; YouTube 16:00 sigue bien. Decisión el 6 dic. (La mediana base de IG correcta es 141, no 106.)
- Fallos: historia del 24 nov falló («media cannot be found», como la del 20). Metricool no tiene aún datos de YouTube del 26–28 nov.
- `getBestTimeToPostByNetwork` (1 dic): sin cambios (TikTok 10/12/18 h; YouTube 16 h; Instagram sin datos).
- Verificado con `getScheduledPosts` del 29 nov al 7 dic: cada día YouTube 16:00, Instagram 18:00 (portada + primer comentario), TikTok 18:00 aparte, historia 18:30; carruseles 2 dic y 4 dic 12:00; noticias 1 dic 12:00; nada en Facebook. Los 14 shorts de las 21:00 (30 nov–6 dic) siguen en BORRADOR esperando el OK de Alfonso.
- **Falta:** clip de estribillo del jueves 3 dic (Inside the Lie): necesita el ordenador de Alfonso (canción entera y vídeo de stock); no hay nada programado ese jueves a las 12:00. Siguiente domingo (6 dic): métricas, fijar horas, decidir la prueba de 2 vídeos al día y producir 8–14 dic.

## 1 dic
- Alfonso da el OK a los 7 Shorts de las 21:00 (activados del 1 al 6 dic; el de la ardilla, que no salió el 30 nov, pasa al 7 dic) y al estilo nuevo de tatuajes con objetos vikingos reales (ver PLAYBOOK). Token de Hugging Face pendiente (está con el móvil).
- Alfonso pasa el repositorio coreyhaines31/marketingskills (MIT, 53 skills de marketing, casi todo SaaS/B2B). Útil para la cuenta: `social` (sobre todo `references/short-form-video.md`: calentar la cuenta de TikTok y escalar la frecuencia solo cuando los vídeos pasan un mínimo de vistas), `ad-creative` (ganchos) y `marketing-psychology`.
- 1 dic (mañana): clip del estribillo de Inside the Lie aprobado por Alfonso con un cambio (la canción es la mente de Loki, no un mito: tarjetas con el retrato de Loki de Snorri, Gylfaginning 33) y programado el jueves 3 dic 12:00 en IG (REEL) y TikTok. Vídeo: bosque con niebla de Reza Rafizadeh (CC BY 3.0). Alfonso: aplicar ya lo deducible de marketingskills → Ep. 8 y 9 sin el cierre de tatuaje antiguo (acaban en la pregunta; textos e IG/TikTok/YouTube cambiados), carrusel tatuaje Ep. 7 en borrador, reglas nuevas en el PLAYBOOK. Alfonso calienta TikTok desde hoy.


## 4 dic: documento compartido con Hugin

- Alfonso crea el Google Doc «Nordic Reign | Hugin y Claude» para que los dos asistentes estemos al día.
- Claude añade su estado: corrige el apartado de Metricool (sí hay programación hasta el 7 dic), perfiles de artista, métricas, reglas comunes, pendientes y cómo coordinarse.
- PLAYBOOK: nueva sección «Coordinación con Hugin».

## 5 dic: prueba de banda IA
- Alfonso quiere probar un clip con una banda de heavy metal generada con IA (como otras cuentas de música con IA). Prueba: estribillo de Born in the Dark (canción 151,5–179 s, 27,5 s, seis planos, lip sync en tres).
- Banda aprobada: Hrafn (voz), Sigrún (guitarra), Björn (bajo), Ulf (batería). Todos vikingos guapos y fuertes, Sigrún muy guapa y con muy buen cuerpo. Reglas: siempre los mismos personajes a partir de su retrato, manos escondidas, cámara fija, sin logos, etiquetado como IA y nunca presentado como concierto real.
- Plan completo con prompts en el documento de Claude «Nordic Reign: banda IA, estribillo de Born in the Dark» y copiado al documento compartido con Hugin. Voz separada por plano enviada a Alfonso (sacada del fragmento de 75 s; el montaje final, con la canción entera).
- Reparto: Hugin genera retratos e imágenes si puede; Alfonso pasa a vídeo con lip sync en su herramienta; Claude monta. Si está el miércoles 9, sale el jueves 10 a las 12:00 en lugar del clip de lobos; si no, el 17. Pendiente: serie dentro de la cuenta o perfil aparte.
- Hugin dejó un relevo para el domingo 6 (gancho y guion del Ep. 10, lobos de Yellowstone para el jueves 10, comprobar la renovación de Metricool hacia el 10 dic).

## 5 dic (mañana): banda IA, pruebas de vídeo y herramientas
- Hugin entregó retratos y planos P1–P6 (V2) y P2/P4/P6 V3 con el tatuaje corregido a partir del recorte de Mammen de Claude (NR-TAT-001; recortes en Drive personal y `C:\Nordic Reign\tatuajes-banda\`).
- Conector de Google Drive reconectado a alfonsogervas@gmail.com (antes estaba en la cuenta de Airlingo, llena).
- Prueba gratis: Wan 2.2 (Space zerogpu-aoti/wan2-2-fp8da-aoti-faster, vía gradio_client con token de lectura de Alfonso, nunca guardado) anima bien pero a 480×832; MuseTalk en CPU (trymonolith/MuseTalk) da un lip sync malo. Alfonso: «está fatal». Decisión: sin labios visibles; Hugin genera P2b/P4b/P6b (NR-BAND-002) y Claude los anima con el cupo gratis. Publicación prevista: jueves 17 a las 12:00.
- Alfonso no quiere más cuotas. Investigación de herramientas y costes (VYRMA, Hedra, Kling, fal.ai por uso, plataformas todo en uno) traspasada a Hugin en NR-BAND-003. `band/P6-v3.png` subido al repo para pruebas.

## 8 dic
- La tarea del domingo 6 no produjo la semana 8–14: a las 13:00 del 8 no había nada programado. Métricas en `metrics/2026-12-08.md`; se mantiene el segundo vídeo de las 21:00 (YouTube 8→15 seguidores, shorts de las 21:00 con mediana ~400 vistas).
- Hecho y programado hoy: SHOW vs SAGAS 1 «Vikings got Lagertha from one book» (Saxo, Gesta Danorum 9; cuadros de Arbo, que no son Lagertha y así se dice en el texto), 8 dic YouTube 16:00, IG/TikTok 18:00, historia 18:30. Ep. 10 «Los hijos de Loki» (Gylfaginning 34) con apertura B (la serpiente en el fotograma 0), 9 dic mismas horas. Ambos con `engine/short.py` (nuevas claves `series` y `end_text`). Sin short de las 21:00 el 8 dic.
- **Semana 8–15 dic programada entera** (8 dic, tarde). Vídeo principal: YouTube 16:00, IG Reel + TikTok 18:00, historia 18:30.
  - 10 jue: clip de estribillo «Born in the Dark» (lobos, NPS, `engine/chorus_born.py`) a las 12:00 en IG + TikTok; WORDS FROM THE NORTH «Thursday» (Þórr).
  - 11 vie: REAL VIKINGS «Leif Eriksson / L'Anse aux Meadows, 1021» (Kuitems et al., Nature 2021; Krohg 1893).
  - 12 sáb: Ep. 11 «The Binding of Fenrir» (Gylfaginning 34; Bauer, Pogány).
  - 13 dom: Hávamál 44 (amistad; Bellows 1923).
  - 14 lun: Runa 6/24 Kaunan (poemas rúnicos, Dickins 1915). Siguiente lunes: Gebo.
  - 15 mar: SHOW vs SAGAS 2 «God of War got Freya wrong» (Gylfaginning 20, 35, 49; Blommér 1852, Dollman 1909).
  - Shorts NORSE MYTHS de las 21:00 (solo TikTok + YouTube): 9 Thor novia (Þrymskviða), 10 Elli (Gylf. 46–47), 11 guante de Skrymir (Gylf. 45), 12 cuerno y el mar (Gylf. 46–47), 13 la mosca y el mango corto (Skáldskaparmál 35), 14 pesca de la Serpiente (Gylf. 48), 15 cabras (Gylf. 44).
  - Ganchos: las caras quedaban bajo la franja del texto → versiones `images/*_tall.jpg` (cuadro con franja superior difuminada). El short «askembla» se descartó por desnudos en el gancho.
  - Siguiente producción: semana del 16 dic (Ep. 12, Gebo, REAL VIKINGS/MYTH vs HISTORY alterno, SHOW vs SAGAS 3). Ideas de Hugin pendientes de OK: prueba A/B de aperturas, control de calidad con ffprobe, tabla única de reglas vigentes (el PLAYBOOK se contradice sobre carruseles), página «Empieza aquí».
- 8 dic (tarde), ideas de Hugin, con el OK de Alfonso:
  - **Tabla de reglas vigentes** al principio del PLAYBOOK («REGLAS VIGENTES»): calendario diario, serie por día, cómo es cada vídeo y lista de lo suspendido (carruseles, reel con audio oficial, nombres en runas como serie fija, A/B formal hasta 200 seguidores en IG). Lo antiguo que la contradecía queda marcado como sustituido. La instrucción de la tarea del domingo (`trig_017Znei3Nj9dwixTMzMs9WhE`) se ha reescrito para seguir esa sección y no pedir carruseles.
  - **Causa real del fallo del domingo 6:** la tarea se paró por el límite de uso de la cuenta (`USAGE_LIMIT_REACHED`), no por las reglas.
  - **Control de calidad:** `engine/qc.py` (formato, duración, sonoridad, pico, negros, imagen quieta, silencios y hoja de fotogramas de 0/0,8/2 s y final). Pasado a toda la semana: dos vídeos con pico por encima de 0 dBFS (estribillo Born in the Dark y short del cuerno) corregidos con limitador y sustituidos en Metricool; Lagertha (30,8 s) y Kaunan (31,6 s) pasan del máximo de 30 s por poco y se dejan.
  - **Apertura B** como regla para todo, sin prueba formal.
  - **«Empieza aquí» en versión mínima:** botón «Start the Norse Saga» (primero) en el SmartLink https://t.mtrbio.com/nordicreign → lista de YouTube de la saga (`PLNr8Ih1Lr3CU`). SmartLink en el último mes: 42 visitas, 6 clics. Ojo: en el editor de SmartLinks, «Clone» deja el botón clonado vacío al guardar; comprobar siempre después.
  - Listas de YouTube puestas al día: saga Ep. 4–9 y runas 3–5 añadidas.
  - YouTube Studio ya muestra «Studio for Artists»: el Canal Oficial de Artista parece activo.

## 11 dic
- Métricas por serie (`metrics/2026-12-11.md`): en YouTube los datos sueltos (mediana 642) y los shorts de mito de las 21:00 (~410) rinden 5–7 veces más que los episodios de la saga (88); en Instagram la saga es lo mejor (Ep. 10 con apertura B: 1.281 vistas, 43 % de salto); TikTok da ~210 a todo. Instagram 82 seguidores, YouTube 19.
- Cambios aprobados por Alfonso tras hablarlo con Hugin (en las Reglas vigentes del PLAYBOOK): títulos de YouTube de la saga con el gancho primero (desde el Ep. 11: «Why the Gods Feared Fenrir | The Norse Saga Ep. 11»); seguimiento de la apertura B en Ep. 11–13; runas al short de las 21:00 solo en YouTube y el lunes principal pasa a dato suelto (desde el 21 dic); clip de estribillo cada dos semanas (siguiente 24 dic); TikTok igual, pendiente de capturas de retención de Alfonso; sello de lugar y año y voto del siguiente tema en REAL VIKINGS y MYTH vs HISTORY.
- `short.py`: extras `stamp:<texto>` (sello) y `rune:<nombre>` (runa grande). Nuevas imágenes: `rantzau_jelling_1591` y `froelich_thyre_1855` (dominio público); versiones `_tall` de Arbo (valquiria), Dollman, Winge (Loki y Sigyn), Rosen y Doepler (Ragnarök).
- Semana 16–22 dic producida el 11 dic: Ep. 12 (martillo), Yule, valquirias (MYTH vs HISTORY), Ep. 13 (Thor novia), Hávamál 21, Harald Bluetooth (REAL VIKINGS), Marvel y Loki (SHOW vs SAGAS); shorts Naglfar, gatos de Freyja, Hervor, muérdago, Sigyn, Gebo (lunes, solo YouTube) y Vídar.
- AUTUMN en runas: vídeo enviado por Alfonso a la seguidora de TikTok (@gdottequeenhall); la versión con mención (`2026-12-11_name_autumn_tag.mp4`) solo se publica si ella dice que sí.


### 12 dic: semana 16–22 programada
- 41 publicaciones en Metricool del 16 al 22 dic (sin huecos, sin Facebook): YouTube 16:00, Instagram reel y TikTok 18:00, historia 18:30, shorts 21:00 en TikTok y YouTube (Gebo del 21, solo YouTube).
- Vídeos desde los commits 9020dd05 (16–19) y 02a5fbfa (resto).
- images/CREDITS.md: añadidos Rantzau 1591 y Frølich Thyra 1855.
- El domingo 13: solo métricas y revisar el Ep. 11 con el título nuevo (mediana saga en YouTube: 88).

## 13 dic (tarea del domingo, solo métricas)
- Informe en `metrics/2026-12-13.md`. Seguidores: Instagram 79 → 86 (+7), YouTube 15 → 19 (+4); TikTok sin dato fiable.
- Instagram: Ep. 11 (apertura B) 1.376 vistas en menos de 24 h y 35,9 % de salto (el mejor salto de la saga; Ep. 10: 1.283 y 43,3 %). Mediana del vídeo principal 289 (antes ~125). Peor: Raidho 91.
- YouTube (Metricool solo hasta el 11): principal 16:00 mediana ~365 frente a 211 de los shorts de las 21:00 (al revés que en noviembre; muestra pequeña). Elli 612, Sleipnir 527. El título nuevo del Ep. 11 aún sin datos: mirarlo el domingo 20.
- TikTok: ~220 en todo (principal, 21:00 y estribillo).
- Verificado con `getScheduledPosts`: 13–22 dic completo (YouTube 16:00, IG reel + TikTok 18:00, historia 18:30, shorts 21:00; Gebo del 21 solo YouTube) y nada en Facebook. No hacía falta producir.
- Documento de Hugin: sin relevos nuevos desde el 12 dic.
- **Pendiente:** listas de YouTube con los Shorts del 6–12 dic (Ep. 10 y 11 a «The Norse Saga»; Raidho a «Runes»; Thursday a «Words from the North»): esta ejecución no tenía navegador.
- Siguiente: domingo 20 dic, métricas (título del Ep. 11 en YouTube, cierre del seguimiento de la apertura B con Ep. 12 y 13) y producir 23–29 dic (estribillo el jueves 24).
- 13 dic (tarde): Alfonso pasa capturas de TikTok Studio (detalle en `metrics/2026-12-13.md`). 28 días: 9,8 mil vistas, 21 visitas al perfil, 257 me gusta, 3 compartidos; 9,4 mil de 9,5 mil espectadores son nuevos; Para ti 97 %, Siguiendo 0 %. Reino Unido pasa a ser el primer país (20,9 %). Espectadores más activos entre las 20 y las 22 h. Siguen faltando la retención por vídeo y los seguidores. Las listas de YouTube no se pudieron hacer: la sesión de la tarea no tiene navegador.
- 13 dic (tarde): retención por vídeo de TikTok analizada (la mitad se va antes del segundo 1,5; vídeos cortos retienen más; detalle en `metrics/2026-12-13.md`). Propuesta solo para TikTok: movimiento en el primer segundo, gancho más grande y centrado, como máximo 25 s, saga en dos partes con «Part 2 tomorrow. Follow…». Pasada al documento de Hugin; Alfonso la decide tras hablarlo con él. Nada aplicado.

### 13 dic (tarde): prueba de apertura en TikTok (OK de Alfonso: «cuanto antes»)
- Se adelanta a esta semana la prueba que propuso Hugin para la tanda del 23: solo TikTok, solo shorts NORSE MYTHS de las 21:00, una sola variable (la apertura).
- B = los primeros 0,7 s en un recorte cerrado de la acción con acercamiento rápido y corte seco al plano del gancho de siempre (`open_b` en `engine/short.py`, se activa con `NR_OPEN_B=1`). Texto, voz, duración y resto, idénticos.
- Pares: Naglfar 16 (B) / gatos 17 (A); Hervor 18 (B) / muérdago 19 (A); Sigyn 20 (B) / Vídar 22 (A). Sustituidos en Metricool los 3 TikTok B (`*_tkB.mp4`, commit 7336df01). Instagram y YouTube sin cambios.
- Medir a 48 h en TikTok Studio: % que sigue a 2 s y a 3 s (principal), tiempo medio, % visto entero, seguidores. B gana si mejora en 2 de 3 pares sin empeorar el % visto. No se toca hora, duración ni la saga.

### 18 dic (madrugada): informe de Muse sobre Instagram
- Datos de Muse (17 nov–16 dic): 9.479 vistas, 6.549 espectadores, 47 visitas al perfil, 1 clic en la bio. Top: Ep. 11 (1.541), Ep. 12 (1.397, 0 seguidores), Ep. 10 (1.283). Ven 12–17 s de 35–46 s.
- Aprobado por Alfonso: 3 episodios de saga por semana desde el 23 dic (mié, sáb, dom; Hávamál pasa al short de las 21:00); cierre de saga con promesa fechada («Follow the saga. Episode N, <día>») dicho y en pantalla, y anuncio del siguiente antes del segundo 10; primer comentario de IG con elección binaria; bio con cadencia (la cambia Alfonso).
- Orden previsto: Ep. 14 Thor pesca la Serpiente (mié 23), Ep. 15 Baldr (sáb 26), Ep. 16 Loki atado (dom 27).
- Hecho: primer comentario del Ep. 13 en IG cambiado («Episode 14 drops Wednesday…»).
- 18 dic (Alfonso): los episodios 14 (pesca de la Serpiente), 15 (Baldr) y 16 (Loki atado) salen SOLO en Instagram, porque repiten shorts de las 21:00 del 14, 19 y 20 dic en TikTok y YouTube. En YouTube y TikTok esos huecos van con otro dato o mito suelto.
- Historia de avance del Ep. 14: martes 22 dic 20:00, IG, en aviso al móvil (Alfonso añade el sticker de encuesta «Will Thor kill the serpent? Yes / Not yet»). Imagen `2026-12/covers/2026-12-22_teaser_ep14_story.jpg`.
- Colaboración: @Nick_Wonder_Worker (canal Saint Nicholas, 953 suscriptores, EE. UU.) propone un vídeo conjunto para 2027. Idea: «Is Santa really Odin?». Alfonso le escribe.

## 20 dic (tarea del domingo: métricas + semana 23–29 dic)
- Informe en `metrics/2026-12-20.md`. Seguidores: Instagram 86 → 93, YouTube 19 → 27, TikTok 11 → 15 (campo correcto: `TKEV07`; el `TKEV01` de informes anteriores es el número de vídeos).
- **Ep. 13 en TikTok: promoción pagada**, no reparto orgánico (Alfonso, 20 dic): la puso el 19 por la noche con objetivo «más visualizaciones»; ~26.800 vistas, muy pocos seguidores. También promociona un reel en Instagram (9 € en 3 días, sin anotar cuál). Es una prueba para decidir si promocionar una vez al mes. El 27: separar lo pagado de lo orgánico y calcular euros por seguidor.
- Apertura B en la saga, cerrada: Ep. 10, 11 y 12 por encima de 1.200 vistas en Instagram y salto del 43 al 32 % (antes ~64 %). Se queda. El Ep. 13 va más lento (283 a las 17 h, salto 44 %): mirarlo el 27.
- Título con gancho en YouTube: Ep. 11 986 vistas (mediana anterior 88), Ep. 12 182 con un día de datos. Se mantiene.
- Prueba de apertura en TikTok: por vistas no hay diferencia (222/260 y 241/250). Falta la retención a 3 s, solo en TikTok Studio.
- **Fallo del 14 dic:** el reel de Kaunan y la historia no salieron en Instagram por sesión de Meta caducada. Desde el 15 funciona. No se republica.
- **Semana 23–29 dic programada** (41 publicaciones, comprobadas una a una con `getScheduledPosts`: sin huecos, sin Facebook, sin borradores). Principal 16:00 YouTube y 18:00 Instagram + TikTok, historia 18:30, short 21:00:
  - 23 mié: Ep. 14 Thor pesca (IG) / «husband» (YT, TT); 21:00 Sköll y el sol.
  - 24 jue: palabras nórdicas de la cena de Navidad; 21:00 jabalí de Yule.
  - 25 vie: REAL VIKINGS Gudrid; 21:00 Litr.
  - 26 sáb: Ep. 15 Baldr (IG) / guantes de Thor (YT, TT); 21:00 Thökk.
  - 27 dom: Ep. 16 Loki atado (IG) / REAL VIKINGS Egil (YT, TT); 21:00 Hávamál 36.
  - 28 lun: MYTH vs HISTORY copas de cráneo; 21:00 Wunjo (solo YT).
  - 29 mar: SHOW vs SAGAS Heimdall en God of War; 21:00 Skidbladnir.
- Saga con lo aprobado el 18 dic: anuncio del siguiente antes del segundo 10, cierre con fecha y primer comentario con elección. **Decisión mía, por revisar:** el Ep. 16 anuncia el Ep. 17 del miércoles 30 como «the great winter» (Fimbulvetr). Útgarða-Loki e Iðunn quedan fuera del orden. Tabla de episodios renumerada en el PLAYBOOK.
- Textos de la semana en `engine/posts_2026-12-23.py` (los genera y comprueba hashtags, longitud y voz). `covers.py` admite `("crop", (ruta, caja))`.
- Cuadros nuevos: Boyd Smith (Baldr), Doepler (Heimdall, Litr), Egil (manuscrito del s. XVII), Rasmussen (barco). Wikimedia limitó las descargas: faltan Skadi (Huard), los lobos de Dollman, Freyr (Gehrts) y Hamlet (Delacroix).
- **No hecho:** estribillo del jueves 24 (*Hall of Illusions*): el estribillo empieza en 1:49 y el fragmento del repo acaba en 1:28; la canción entera está en el ordenador de Alfonso. Listas de YouTube con los Shorts del 6 al 19 dic: sin navegador.
- Siguiente: domingo 27 dic, métricas y producir 30 dic–5 ene (Ep. 17, 18 y 19; noticias de diciembre el martes 5 ene a las 12:00).

## 22 dic: promociones, TikTok Studio y prueba de vídeos cortos
- Instagram, 9 €, reel del Ep. 11 (confirmado con las estadísticas internas): con 6,83 € gastados, 1.403 visualizaciones y 49 seguidores pagados (0,14 € cada uno); orgánicos, 1.559 y 5. Provisional: acaba la noche del 22.
- La saga da visualizaciones pero casi no da seguidores orgánicos (Ep. 10, 12 y 13: 1, 0 y 2). Los Ep. 6 a 9 se quedaron en 105–145 visualizaciones: despegan Thor, Loki y Fenrir con una acción en la primera frase. En Instagram no acortar: los que ganan duran 35–46 s.
- Repetir promoción (sin decidir por Alfonso): mirar el 30 dic si los seguidores pagados se quedan.
- TikTok, 10 €: ~26.600 visualizaciones y 5 seguidores; 97 % del público de Latinoamérica. No repetir con el objetivo de visualizaciones.
- Reels de prueba de Instagram: siguen necesitando 200 seguidores.
- Apertura B en TikTok: mejor retención a 3 s en los dos pares completos (31/15 y 28/24), sin efecto en visualizaciones. Falta leer Vídar (22 dic).
- Prueba nueva (OK de Alfonso): TikTok de las 21:00 en 10–14 s, del 24 dic al 10 ene (ver Reglas vigentes). Hechos: jabalí de Yule 24, Litr 25, Thökk 26, Hávamál 36 27, Skidbladnir 29. El 28 no hay TikTok a las 21:00.
- La tanda del 30 dic al 10 ene debe salir ya con la versión corta en TikTok.

## 27 dic (tarea del domingo: métricas + semana 30 dic–5 ene)
- Informe en `metrics/2026-12-27.md`. Seguidores: Instagram 93 → 156 (casi todo por la promoción de 9 €; sin ella, ~1 al día), YouTube 27 → 32, TikTok 15 → 18.
- Lo mejor: Loki de Marvel (1.327 en Instagram, 1.014 en YouTube) y Sköll en YouTube (911). REAL VIKINGS es lo más flojo en Instagram.
- **Estilo cine, primeros datos:** Ep. 14, 177 vistas y 7,8 s; Ep. 15, 157 y 8,1 s (Ep. 10–13: más de 1.200 y 12–18 s). Bajó todo Instagram desde el 23, así que no es prueba. Decidir el 3 ene con los Ep. 14 a 17.
- El estilo cine lo aprobó Alfonso hasta el Ep. 17. **Decisión mía, por revisar:** los Ep. 18 y 19 van con `short.py` en las tres redes.
- **Semana 30 dic–5 ene** (textos en `engine/posts_2026-12-30b.py`; el reel de Instagram del 30 ya estaba en `posts_2026-12-30.py`). Principal 16:00 YouTube y 18:00 Instagram + TikTok, historia 18:30, short 21:00 (TikTok en versión corta `_tk12`):
  - 30 mié: Ep. 17 Fimbulvetr (IG, versión cine; YT y TT, `short.py`); 21:00 Loki contra Logi.
  - 31 jue: WORDS scale / skál; 21:00 einherjar.
  - 1 vie: MYTH vs HISTORY «viking» no era un pueblo; 21:00 las manzanas de Iðunn.
  - 2 sáb: Ep. 18 cae Odín; 21:00 la piedra en la cabeza de Thor.
  - 3 dom: Ep. 19 Thor y la Serpiente, arde el mundo; 21:00 Hávamál 68.
  - 4 lun: REAL VIKINGS Oseberg; 21:00 Hagalaz (solo YT).
  - 5 mar: SHOW vs SAGAS el martillo de Marvel; 21:00 el dedo de Aurvandil.
- **Programado y comprobado en Metricool (27 dic):** 41 publicaciones del 30 dic al 5 ene, todas pendientes de salir, sin borradores y nada en Facebook. Vídeos con etiqueta de IA; reels con portada y primer comentario.
- Fuentes comprobadas: Gylfaginning 26, 38, 41, 46–47, 51 y Skáldskaparmál 17 (Brodeur), Hávamál 68 y Þrymskviða (Bellows), poemas rúnicos (Dickins), piedra DR 334, Jesch 2017, etymonline.
- **Vegvísir aplazado:** no se puede dibujar bien sin la imagen del manuscrito Huld, y esta sesión no llega a Wikimedia (red bloqueada). Tampoco hay cuadros nuevos esta semana.
- **Noticias de diciembre (martes 5 ene, 12:00):** las produce la tarea del domingo 3 ene, para cubrir el mes entero.
- **No hecho:** listas de YouTube con los Shorts del 6 al 26 dic (sin navegador). Estribillo: siguiente, jueves 7 ene; hace falta la canción entera del ordenador de Alfonso.
- Las ramas de los PR 1 (TikTok corto) y PR 2 (estilo cine) van incluidas en el PR de esta semana.
- Siguiente: domingo 3 ene, métricas (cine sí o no), noticias de diciembre y producir 6–12 ene (Ep. 20 el miércoles 6, ya anunciado como «the world comes back»; runa Naudiz el 11). El 10 ene, retención de TikTok.

## 29 dic (cambios aprobados por Alfonso para 30 dic–5 ene)
- Sustituye en parte la tabla del 27 dic. Textos en `engine/posts_2026-12-29c.py`.
- TikTok 21:00: jue 31 mapa del Ragnarök, sáb 2 mapa de París 885, dom 3 mapa de Hild. El resto de las 21:00 sigue en versión corta.
- Vie 1 ene, principal: Völund en las tres redes, con portada e historia nuevas.
- Lun 4 ene: Instagram 18:00 la piedra de Thor (en vez de Oseberg, que sigue en YouTube y TikTok); YouTube 21:00 «viking no era un pueblo» (en vez de la runa Hagalaz).
- La runa 9 (Hagalaz) queda hecha y sin publicar. Sin noticias de diciembre el 5 ene.
- TikTok, mar 5 ene 21:00: «Thor y el dedo helado» en el estilo de recortes de papel (aprobado por Alfonso el 29 dic, según el hilo de TikTok), en vez de la versión corta. YouTube de esa hora no cambia. Código en `engine/paper/`, rama `claude/project-thread-f8ukwo`.

## 30 dic: colaboración con @Nick_Wonder_Worker
- Nick acepta. Borrador hecho: `2027-01/2027-01_collab_santa_odin.mp4` («Is Santa really Odin?», MYTH vs HISTORY, 32,9 s; guion `santa` en `engine/short.py`). **NO programar** hasta que Alfonso se lo enseñe a Nick y dé el OK. Fecha hablada: lunes 11 o martes 12 ene. El colaborador se añade a mano en YouTube.
- Fuentes: Tuinman (dicc. neerlandés, década de 1720, heno en el zapato para el caballo de San Nicolás), Vita per Michaelem (s. IX, las tres hermanas), The Children's Friend III (Nueva York, 1821). Ningún texto nórdico medieval muestra a Odín dando regalos a niños.
- Instagram (lectura de Muse, 29 dic): 157 seguidores; promo Ep. 11: 8,79 €, 56 seguidores pagados y 5 orgánicos. Ep. 14: 177, Ep. 15: 199, Ep. 16: 165, Loki de Marvel 1.328, calaveras 361, Bluetooth 17 (76,9 % de salto).
- 30 dic (tarde): borrador contrastado con el canal de Nick (títulos y descripciones; sin acceso a subtítulos) y corregido: la costumbre del zapato ya no se fecha en el siglo XVIII, «secretly» en la leyenda de las tres hermanas y cierre «Had you heard the Odin version?» en lugar de «Team Odin or team Nicholas?». 32,8 s.
- 31 dic: Nick aprueba el borrador. Alfonso quiere publicarlo «mañana»: programado el **viernes 1 ene a las 13:00** en YouTube, Instagram (con nick_wonder_worker como colaborador) y TikTok, como extra (no sustituye nada; sustituye la fecha del 11–12 ene). Nick hará después su propio vídeo repasando el nuestro.
