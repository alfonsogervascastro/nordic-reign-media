"""Finishes fenrir.py with the voice, sound and captions of tyr_film.py.   python3 fenrir_film.py <frames dir> <out.mp4> | <frames dir> stills <out.jpg> 1 5 9"""
import math
import numpy as np
import film, tyr_film

AZ, EL = math.radians(-10.5), math.radians(23)                                # the sun of fenrir.py
film.SUN = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
tyr_film.LIFT = {k: (255 * (np.arange(256) / 255) ** .92).astype(np.uint8) for k in tyr_film.LIFT}

if __name__ == "__main__": tyr_film.main()
