"""Musique douce ORIGINALE (générée, libre de droits) pour les vidéos Campus Bourse.

Chaque Reel a SON morceau, différent chaque jour (demande de l'utilisateur du 10 déc 2026 : « des musiques différentes
et douces pour chaque Reel »). Le morceau est tiré d'une graine = (nom du Reel, date) : tonalité, grille d'accords,
tempo, instrument principal, nappe, motif d'arpège, mélodie et basse changent ; le caractère reste doux (volume
modéré, attaques souples, aigus adoucis, fondus d'entrée et de sortie).

Usage dans le code : musique_douce.piste(duree_s, "une" | "bilan" | "carte" | "produit" | ..., date=None) -> int16 (N, 2)
Ligne de commande : python3 -I outils/musique_douce.py <sortie.wav> [durée_s=27] [nom=essai] [date=AAAA-MM-JJ]
Compatibilité : compose(duree, variante) existe toujours (variante = n'importe quel entier).
Dépend uniquement de numpy.
"""
import sys, wave, datetime, hashlib
import numpy as np

SR = 44100

def hz(n): return 440.0 * 2 ** ((n - 69) / 12)

# Grilles douces (degrés en demi-tons depuis la tonique, accords de 4 sons en position serrée), en do
_I, _ii, _iii, _IV, _V, _vi = ([0, 7, 16, 23], [2, 9, 17, 24], [4, 11, 19, 26], [5, 12, 21, 28], [7, 14, 23, 29], [9, 16, 24, 31])
_IVadd9, _Vsus, _Imaj9, _vi9 = [5, 12, 19, 21], [7, 14, 17, 24], [0, 7, 14, 23], [9, 16, 23, 24]
_bVII, _bVI, _i, _iv = [10, 17, 22, 26], [8, 15, 24, 27], [0, 7, 15, 22], [5, 12, 20, 27]
GRILLES = [
    [_I, _vi, _IV, _V], [_IV, _V, _vi, _I], [_ii, _V, _I, _vi], [_vi, _IV, _I, _V],
    [_Imaj9, _IVadd9, _vi9, _Vsus], [_I, _iii, _IV, _IV], [_vi, _ii, _V, _I], [_IV, _I, _V, _vi],
    [_i, _bVI, _bVII, _i], [_i, _iv, _bVII, _bVI], [_I, _bVII, _IV, _I], [_I, _V, _vi, _IVadd9],
]
INSTRUMENTS = ["piano", "rhodes", "harpe", "kalimba", "celesta", "marimba", "guitare"]
NAPPES = ["cordes", "chaude", "legere"]
MOTIFS = [[0, 2, 3, 2, 1, 2, 3, 2], [0, 1, 2, 3, 2, 1, 2, 1], [0, 2, 1, 3, 0, 2, 1, 3], [0, 3, 2, 3, 1, 3, 2, 3],
          [0, 1, 2, 1, 3, 1, 2, 1], [0, None, 2, 3, None, 2, 1, None]]
PENTA = [0, 2, 4, 7, 9]

# ---------- timbres (synthèse additive, vectorisée) ----------
def _env(t, att, dec): return np.minimum(1, t / att) * np.exp(-t * dec)

def note(instr, f, n, rng=None):
    t = np.arange(n) / SR; tw = 2 * np.pi * f * t
    if instr == "piano":
        s = sum(w * np.sin(k * tw * (1 + .0004 * k * k)) * np.exp(-t * (2.4 + .9 * k)) for k, w in ((1, 1), (2, .4), (3, .15), (4, .06)))
        return s * np.minimum(1, t / .006)
    if instr == "rhodes":
        s = np.sin(tw + 1.4 * np.exp(-t * 3) * np.sin(tw)) * (1 + .12 * np.sin(2 * np.pi * 4.5 * t))
        return s * _env(t, .01, 1.6)
    if instr in ("harpe", "guitare"):
        dec, br = (1.3, .9) if instr == "harpe" else (2.0, 1.6)
        s = sum(np.sin(k * tw) / k ** (1.1 if instr == "harpe" else .8) * np.exp(-t * (dec + br * k)) for k in range(1, 8))
        return s * np.minimum(1, t / .004)
    if instr == "kalimba":
        return (np.sin(tw) + .22 * np.sin(6.27 * tw) * np.exp(-t * 9)) * _env(t, .003, 3.2)
    if instr == "celesta":
        return (np.sin(tw) + .3 * np.sin(2.76 * tw) * np.exp(-t * 3) + .12 * np.sin(5.4 * tw) * np.exp(-t * 6)) * _env(t, .004, 1.7)
    if instr == "marimba":
        return (np.sin(tw) + .25 * np.sin(3.93 * tw) * np.exp(-t * 12)) * _env(t, .004, 4.2)
    return np.sin(tw) * _env(t, .01, 2)

def nappe(kind, freqs, n):
    t = np.arange(n) / SR; s = np.zeros(n)
    if kind == "legere": return s
    for f in freqs:
        for d in (-.18, .18):
            ph = 2 * np.pi * (f + d) * t
            if kind == "cordes": s += sum(np.sin(k * ph) / k ** 1.6 for k in range(1, 6)) * (1 + .04 * np.sin(2 * np.pi * 5 * t))
            else: s += np.sin(ph) + .2 * np.sin(2 * ph)
    env = np.minimum(1, t / 1.4) * np.minimum(1, np.maximum(0, n / SR - t) / 1.2)
    return s * env / (len(freqs) * 2)

def _adoucir(x, fc):
    """Passe-bas doux par FFT (atténue les aigus au-dessus de fc)."""
    X = np.fft.rfft(x, axis=0); fr = np.fft.rfftfreq(x.shape[0], 1 / SR)
    g = 1 / np.sqrt(1 + (fr / fc) ** 4)
    return np.fft.irfft(X * (g[:, None] if x.ndim == 2 else g), n=x.shape[0], axis=0)

def _graine(*cles): return int(hashlib.sha256("|".join(map(str, cles)).encode()).hexdigest()[:12], 16)

def plan(nom="essai", date=None):
    """Paramètres musicaux du morceau (nom du Reel, date) : déterministes, variés d'un Reel et d'un jour à l'autre."""
    date = date or datetime.date.today().isoformat()
    r = np.random.default_rng(_graine(nom, date))
    jour = datetime.date.fromisoformat(date).toordinal()
    k = sum(map(ord, nom))  # décale l'instrument et la grille par Reel : jamais le même instrument le même jour
    return {"nom": nom, "date": date,
            "grille": int((jour * 5 + k) % len(GRILLES)),
            "instrument": INSTRUMENTS[(jour + k) % len(INSTRUMENTS)],
            "instrument2": INSTRUMENTS[(jour + k + 3) % len(INSTRUMENTS)] if r.random() < .5 else None,
            "nappe": NAPPES[int(r.integers(len(NAPPES)))],
            "motif": int(r.integers(len(MOTIFS))),
            "tonique": int(52 + r.integers(-4, 6)),          # mi grave ± (ton doux, médium)
            "tempo": int(r.integers(64, 86)),
            "melodie": bool(r.random() < .7),
            "basse": bool(r.random() < .75),
            "seed": int(r.integers(1 << 30))}

def compose_plan(duree, P):
    r = np.random.default_rng(P["seed"]); g = GRILLES[P["grille"]]; T0 = P["tonique"]
    N = int(duree * SR); out = np.zeros((N + SR * 6, 2))
    beat = 60 / P["tempo"]; mesure = 4 * beat; n_mes = int(np.ceil(duree / mesure)) + 1
    motif = MOTIFS[P["motif"]]
    def put(sig, p, gain, pan):
        p = int(p); L = min(len(sig), out.shape[0] - p)
        if L > 0: out[p:p + L, 0] += sig[:L] * gain * (1 - pan); out[p:p + L, 1] += sig[:L] * gain * (1 + pan)
    mel_prev = 2
    for m in range(n_mes):
        acc = [T0 + x for x in g[m % 4]]; d0 = m * mesure * SR; L = int(mesure * SR * 1.2)
        put(nappe(P["nappe"], [hz(x) for x in acc], L), d0, .26, 0)
        if P["basse"]:
            nb = int(mesure * SR); tb = np.arange(nb) / SR
            put(np.sin(2 * np.pi * hz(acc[0] - 12) * tb) * np.minimum(1, tb / .05) * np.exp(-tb * .9), d0, .20, 0)
        inst = P["instrument2"] if (P["instrument2"] and m % 8 >= 4) else P["instrument"]
        for j, i in enumerate(motif):
            if i is None or (r.random() < .08): continue
            put(note(inst, hz(acc[i] + 12), int(2.4 * SR)), d0 + j * beat / 2 * SR, .15 * (.85 + .3 * r.random()), -.25)
        if P["melodie"] and m % 2 == 1 and m < n_mes - 1:   # phrase sobre sur la gamme pentatonique, une mesure sur deux
            for j in range(4):
                if r.random() < .35: continue
                mel_prev = int(np.clip(mel_prev + r.choice([-1, 0, 1, 1, -1, 2, -2]), 0, 9))
                deg = PENTA[mel_prev % 5] + 12 * (mel_prev // 5)
                put(note(P["instrument"], hz(T0 + 24 + deg), int(2.8 * SR)), d0 + j * beat * SR, .11, .3)
    rev = out.copy()   # réverbération douce (échos atténués, décalés gauche/droite)
    for dl, gg in ((.029, .33), (.043, .29), (.071, .25), (.113, .2), (.179, .15), (.263, .1)):
        k = int(dl * SR); rev[k:, 0] += gg * out[:-k, 1]; rev[k:, 1] += gg * out[:-k, 0]
    s = _adoucir(rev[:N], 5200)
    t = np.arange(N) / SR; s *= (np.minimum(1, t / 1.5) * np.minimum(1, (duree - t) / 2.5))[:, None]
    s = s / (np.max(np.abs(s)) + 1e-9) * .5                      # crête ≈ −6 dBFS : fond sonore doux
    return (s * 32767).astype(np.int16)

def piste(duree, nom="essai", date=None):
    return compose_plan(duree, plan(nom, date))

def compose(duree=27.0, variante=0):
    """Compatibilité avec l'ancien appel : une variante entière donne un morceau différent."""
    return piste(duree, f"variante-{variante}")

def ecrire(path, data):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())

if __name__ == "__main__":
    a = sys.argv; out = a[1]; d = float(a[2]) if len(a) > 2 else 27.0
    nom = a[3] if len(a) > 3 else "essai"; date = a[4] if len(a) > 4 else None
    ecrire(out, piste(d, nom, date)); print("ok", out, plan(nom, date))
