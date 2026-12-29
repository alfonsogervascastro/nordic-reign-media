# Estilo «recortes de papel» (29 dic 2026, aprobado por Alfonso)

Un mito contado con dibujos hechos por código. Sin cuadros ni 3D. 15 s de vídeo son unos 75 s de cálculo.

- `kit.js`: el papel (degradado, sombra, borde iluminado, grano), resplandores y estrellas. Sirve para cualquier historia.
- `toe.js`: dibujos. Reutilizables: `sky`, `ridge`, `wave`, `floe`, `snow`, `thor`, `man`, `foot`, `hand`.
- `film.js`: los planos de la historia, atados a los tiempos de cada palabra (`TM.S`, `TM.W`), y los subtítulos.
- `toe.py`: frases de la voz, música y efectos. `render.py`: voz, fotogramas y montaje.

Desde `engine/`, con `NR_ASR` apuntando al modelo Parakeet y `opencv-python-headless` instalado:
`python3 paper/render.py toe out.mp4`, o `... out.jpg 0,4,9.3` para ver solo esos segundos (4 s de espera).

Reglas: el dibujo más raro de la historia, en el primer fotograma; nada de sangre; subtítulos por encima de los 1.500 px; crédito «original paper-cut animation, made with AI».
Primer vídeo: TikTok, martes 5 ene 2027, 21:00.
