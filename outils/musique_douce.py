"""Musique douce ORIGINALE (générée, libre de droits) pour les vidéos Campus Bourse.

Usage : python3 -I outils/musique_douce.py <sortie.wav> [durée_s=27] [variante=0]
Nappes calmes + piano léger en arpèges, ~72 bpm, fondu d'entrée et de sortie.
La variante (0..3) change la grille d'accords, pour ne pas avoir toujours le même morceau.
"""
import sys, wave
import numpy as np

SR = 44100

def hz(n):  # n = numéro MIDI
    return 440.0 * 2 ** ((n - 69) / 12)

GRILLES = [
    [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 62]],   # Cmaj7 Am7 Fmaj7 G6
    [[41, 48, 57, 64], [43, 50, 59, 62], [45, 52, 60, 67], [48, 55, 64, 67]],   # F G Am C
    [[50, 57, 65, 72], [43, 50, 59, 65], [48, 55, 64, 71], [45, 52, 60, 64]],   # Dm9 G7 Cmaj7 Am
    [[45, 52, 60, 67], [41, 48, 57, 65], [48, 55, 64, 67], [43, 50, 59, 66]],   # Am F C G
]

def pad(freqs, n):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for d in (-0.15, 0.15):
            s += np.sin(2 * np.pi * (f + d) * t) + 0.25 * np.sin(2 * np.pi * 2 * (f + d) * t)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (n / SR - t) / 1.2)
    return s * env / (len(freqs) * 2)

def piano(f, n):
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)
    return s * np.exp(-t * 2.8) * np.minimum(1, t / 0.008)

def compose(duree=27.0, variante=0):
    grille = GRILLES[variante % len(GRILLES)]
    N = int(duree * SR); out = np.zeros(N + SR * 12)
    beat = 60 / 72; mesure = 4 * beat; n_mes = int(np.ceil(duree / mesure))
    motif = [0, 2, 3, 2, 1, 2, 3, 2]
    for m in range(n_mes):
        acc = grille[m % 4]; d0 = int(m * mesure * SR); L = int(mesure * SR * 1.15)
        out[d0:d0 + L] += 0.30 * pad([hz(x) for x in acc], L)
        out[d0:d0 + int(mesure * SR)] += 0.22 * np.sin(2 * np.pi * hz(acc[0] - 12) * np.arange(int(mesure * SR)) / SR) * np.exp(-np.arange(int(mesure * SR)) / SR * 0.8)
        for k, i in enumerate(motif):
            p = int((m * mesure + k * beat / 2) * SR); Lp = int(2.2 * SR)
            out[p:p + Lp] += 0.16 * piano(hz(acc[i] + 12), Lp)
    # réverbération simple (échos atténués)
    rev = out.copy()
    for dl, g in ((0.031, .35), (0.047, .3), (0.083, .25), (0.127, .2), (0.211, .15)):
        k = int(dl * SR); rev[k:] += g * out[:-k]
    s = rev[:N]
    t = np.arange(N) / SR
    s *= np.minimum(1, t / 1.5) * np.minimum(1, (duree - t) / 2.5)
    s = s / (np.max(np.abs(s)) + 1e-9) * 0.5          # volume doux (≈ −6 dBFS en crête)
    st = np.stack([s, np.roll(s, int(0.012 * SR))], 1)  # léger élargissement stéréo
    return (st * 32767).astype(np.int16)

if __name__ == "__main__":
    out = sys.argv[1]; d = float(sys.argv[2]) if len(sys.argv) > 2 else 27.0
    v = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    data = compose(d, v)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    print("ok", out)
