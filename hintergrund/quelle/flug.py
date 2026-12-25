"""Baut die endlosen Fraktalfluege ../goldspirale.js, ../nordlicht.js, ../glut.js und ../amethyst.js.
Aufruf in diesem Ordner: python3 flug.py [name ...]  (braucht numpy, pillow und mpmath)
Test: python3 -m unittest test_flug

Jeder Flug zielt auf eine winzige Kopie der Mandelbrot-Menge tief im Rand der Menge.
Das Ziel ist der Punkt, an dem diese Kopie auf sich selbst passt: Am Ende steht dasselbe Bild wie am Anfang.
Der Browser rechnet die Bilder selbst (features/fraktalflug.js). Hier entstehen nur der Umlauf des Kerns
der Kopie (dafuer ist hohe Genauigkeit noetig), Tiefe, Drehung, Schrittzahlen, Farben und ein stehendes Bild."""
import base64
import io
import json
import math
import os
import sys
from dataclasses import dataclass

import mpmath as mp
import numpy as np
from PIL import Image

mp.mp.dps = 60
WEITE = 2.7             # kurze Seite der Sicht am Anfang, in der Zahlenebene
RINGDICHTE = 1.25       # Farbringe je Einheit der Wurzel aus der Fluchtzahl
FLUCHTRADIUS = 100
UEBERGANG = 3           # wie in features/fraktalflug.js
MAX_SCHRITTE = 5000     # Grenze fuer schwache Grafikkarten


@dataclass(frozen=True)
class Flug:
    """periode und kern: Mitte der kleinen Kopie; szene: Stufe fuer das stehende Bild; sek: Umlauf der Farbtabelle."""
    periode: int
    kern: tuple[str, str]
    szene: float
    sek: int
    farben: str


@dataclass(frozen=True)
class Bahn:
    umlauf: np.ndarray      # Umlauf des Kerns, komplex; beginnt bei 0
    stufen: int             # Verdopplungen bis zur kleinen Kopie
    faktor: float           # Massstab je Stufe, knapp um 1/2
    drehung: float          # Drehung der Kopie gegen die ganze Menge
    abstand: complex        # vom Kern zum Ziel


FLUEGE = {
    'goldspirale': Flug(101, ('-0.74851993119350684803898768912385995684439213523453', '0.10763782517782936006413138827361778478302686623966'),
                        8.5, 26, '#06203f #0b5a86 #12a5ad #9fe6cc #fff3cc #ffc044 #dd6420 #6a1c40'),
    'nordlicht': Flug(163, ('-0.085078609035460675321429428644335004119900760323868', '0.65674181064527704216437028689820308000539030427919'),
                      16.5, 25, '#0a1440 #1f4bb0 #0fa3b0 #22d69a #dcfcc0 #8fe0f0 #9070f0 #52209a'),
    'glut': Flug(63, ('0.29290497780698173664752116226773002456282119676014', '-0.013700467867577965252015331965163455157018975269383'),
                 14.5, 26, '#1d0716 #5e0f2e #b3263a #ef6a3a #ffc27a #fff0d8 #e58fa0 #7a2c6b'),
    'amethyst': Flug(89, ('-0.74308369496176000639063293715588872626098343600789', '0.13157896190660864629387313880552895372743648284919'),
                     12.5, 24, '#0b0b1e #2c2560 #6a45b8 #c77be0 #ffd9ec #f0a48c #b0563f #40203c'),
}

# ---- Farben (Oklab, damit die Uebergaenge fuers Auge gleichmaessig sind) ----
RGB_LMS = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
LMS_LAB = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])


def nach_oklab(rgb: np.ndarray) -> np.ndarray:
    return np.cbrt((rgb ** 2.2) @ RGB_LMS.T) @ LMS_LAB.T


def nach_rgb(lab: np.ndarray) -> np.ndarray:
    return np.clip((lab @ np.linalg.inv(LMS_LAB).T) ** 3 @ np.linalg.inv(RGB_LMS).T, 0, 1) ** (1 / 2.2)


def farbtabellen(hexfarben: str, n: int = 96) -> dict[str, np.ndarray]:
    """Geschlossener Farblauf; "hell" sind dieselben Farben in Pastell."""
    ecken = nach_oklab(np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in hexfarben.split()]))
    stelle = np.arange(n) / n * len(ecken)
    i = stelle.astype(int)
    u = (stelle - i)[:, None]
    u = (u * u * (3 - 2 * u) + u) / 2
    dunkel = ecken[i] * (1 - u) + ecken[(i + 1) % len(ecken)] * u
    hell = dunkel * [1, .92, .92]
    hell[:, 0] = .74 + .23 * (dunkel[:, 0] - dunkel[:, 0].min()) / np.ptp(dunkel[:, 0])
    return {'dunkel': nach_rgb(dunkel), 'hell': nach_rgb(hell)}


def farbe(tabelle: np.ndarray, phase: np.ndarray) -> np.ndarray:
    n = len(tabelle)
    f = (phase % 1) * n
    i = f.astype(int)
    u = (f - i)[..., None]
    return tabelle[i % n] * (1 - u) + tabelle[(i + 1) % n] * u


# ---- Bahn ----
def finde_kern(c: mp.mpc, periode: int) -> mp.mpc:
    """Newton-Verfahren: der Punkt c, dessen Umlauf nach "periode" Schritten wieder bei 0 ist."""
    for _ in range(40):
        z = d = mp.mpc(0)
        for _ in range(periode):
            d = 2 * z * d + 1
            z = z * z + c
        c -= z / d
        if abs(z / d) < mp.mpf(10) ** -50:
            return c
    raise ValueError('Kern nicht gefunden')


def lage_der_kopie(c: mp.mpc, periode: int) -> mp.mpc:
    """Groesse und Drehung der kleinen Kopie gegen die ganze Menge."""
    produkt = summe = mp.mpc(1)
    z = mp.mpc(0)
    for _ in range(1, periode):
        z = z * z + c
        produkt *= 2 * z
        summe += 1 / produkt
    return 1 / (summe * produkt ** 2)


def bahn_zu(flug: Flug) -> Bahn:
    c = finde_kern(mp.mpc(*flug.kern), flug.periode)
    lage = lage_der_kopie(c, flug.periode)
    groesse = float(abs(lage))
    stufen = round(-math.log2(groesse))
    umlauf, z = [], mp.mpc(0)
    for _ in range(flug.periode):
        umlauf.append(complex(z))
        z = z * z + c
    return Bahn(np.array(umlauf), stufen, groesse ** (1 / stufen), float(mp.arg(lage)), complex(c * lage / (1 - lage)))


# ---- Bild ----
def rechne(umlauf: np.ndarray, dc: np.ndarray, pixel: float, schritte: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Dieselbe Rechnung wie im Shader. Ergibt Fluchtzahl (-1 im Inneren), Abstand zum Rand in Bildpunkten und Neigung."""
    c = dc.ravel()
    fluchtzahl, rand, neigung = np.full(c.size, -1.), np.zeros(c.size), np.zeros(c.size, complex)
    offen = np.arange(c.size)
    d, z, ableitung, m = np.zeros(c.size, complex), np.zeros(c.size, complex), np.zeros(c.size, complex), np.zeros(c.size, int)
    for n in range(1, schritte + 1):
        ableitung = 2 * z * ableitung + pixel
        d = (2 * umlauf[m] + d) * d + c[offen]
        m = (m + 1) % len(umlauf)
        z = umlauf[m] + d
        weg = np.abs(z) > FLUCHTRADIUS
        if weg.any():
            ziel, r = offen[weg], np.abs(z[weg])
            fluchtzahl[ziel] = n + 1 - np.log2(np.log(r) / np.log(FLUCHTRADIUS))
            rand[ziel] = 2 * r * np.log(r) / np.abs(ableitung[weg])
            u = z[weg] / ableitung[weg]
            neigung[ziel] = u / np.abs(u)
            offen, d, z, ableitung, m = (x[~weg] for x in (offen, d, z, ableitung, m))
            if not offen.size:
                break
        neu = (np.abs(z) < np.abs(d)) | (m == 0)
        d, m = np.where(neu, z, d), np.where(neu, 0, m)
    return fluchtzahl.reshape(dc.shape), rand.reshape(dc.shape), neigung.reshape(dc.shape)


def rechne_stufe(bahn: Bahn, stufe: float, breite: int, hoehe: int, schritte: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    pixel = WEITE * bahn.faktor ** stufe / min(breite, hoehe)
    x, y = (np.arange(breite) + .5 - breite / 2) * pixel, (np.arange(hoehe) + .5 - hoehe / 2) * pixel
    dreh = np.exp(1j * bahn.drehung * stufe / bahn.stufen)
    fluchtzahl, rand, neigung = rechne(bahn.umlauf, bahn.abstand + (x[None] + 1j * y[:, None]) * dreh, pixel, schritte)
    neigung = neigung / dreh
    return fluchtzahl, rand, -.6 * neigung.real - .8 * neigung.imag


def schrittzahlen(bahn: Bahn) -> list[int]:
    """Je Stufe genug Schritte fuer den feinen Rand, aber nicht mehr. Sonst wird die schwarze Flaeche teuer."""
    ergebnis = []
    for stufe in range(bahn.stufen + UEBERGANG):
        probe = 60 * len(bahn.umlauf) if stufe > bahn.stufen - 3 else 2500
        felder = [rechne_stufe(bahn, stufe, b, h, probe)[0] for b, h in ((160, 90), (60, 120))]
        zahlen = max((f[f > 0] for f in felder), key=len)
        ergebnis.append(min(MAX_SCHRITTE, int(np.percentile(zahlen, 99.5) * 1.35 + 60)))
    return ergebnis


def stehendes_bild(bahn: Bahn, szene: float, tabelle: np.ndarray, hell: bool, breite: int = 960, hoehe: int = 540) -> bytes:
    """JPEG fuer Browser ohne WebGL 2; doppelt gerechnet und verkleinert."""
    fluchtzahl, rand, relief = rechne_stufe(bahn, szene, 2 * breite, 2 * hoehe, 3000)
    nah = np.where(fluchtzahl < 0, 0, rand / (rand + .55))
    licht = nah * (.97 + .09 * relief) if hell else nah * (.96 + .24 * relief)
    bild = farbe(tabelle, np.sqrt(np.maximum(fluchtzahl, 0)) * RINGDICHTE) * licht.clip(0, 1)[..., None]
    if hell:
        bild += ((1 - nah) * .93)[..., None]
    bild = bild.reshape(hoehe, 2, breite, 2, 3).mean((1, 3))
    puffer = io.BytesIO()
    Image.fromarray((bild.clip(0, 1) * 255).astype(np.uint8)).save(puffer, 'JPEG', quality=70)
    return puffer.getvalue()


# ---- Ausgabe ----
def b64(daten: bytes) -> str:
    return base64.b64encode(daten).decode()


def baue(name: str, flug: Flug) -> None:
    bahn, tabellen = bahn_zu(flug), farbtabellen(flug.farben)
    os.makedirs('bau', exist_ok=True)
    still = {}
    for stimmung, tabelle in tabellen.items():
        jpeg = stehendes_bild(bahn, flug.szene, tabelle, stimmung == 'hell')
        with open(f'bau/flug-{name}-{stimmung}.jpg', 'wb') as datei:
            datei.write(jpeg)
        still[stimmung] = 'data:image/jpeg;base64,' + b64(jpeg)
    umlauf = np.stack([bahn.umlauf.real, bahn.umlauf.imag], -1).astype('<f4')
    daten = dict(flug=1, stimmungen=['dunkel', 'hell'], pos=[.5, .5], weite=WEITE, stufen=bahn.stufen, faktor=bahn.faktor, drehung=bahn.drehung,
                 abstand=[bahn.abstand.real, bahn.abstand.imag], dichte=RINGDICHTE, szene=flug.szene, schritte=schrittzahlen(bahn), sek=flug.sek,
                 farben={s: np.rint(t * 255).astype(int).tolist() for s, t in tabellen.items()}, umlauf=b64(umlauf.tobytes()), still=still)
    text = f'(window.CC_BILDER=window.CC_BILDER||{{}}).{name}={json.dumps(daten, separators=(",", ":"))};\n'
    with open(f'../{name}.js', 'w') as datei:
        datei.write(text)
    print(name, len(text) // 1000, 'KB,', bahn.stufen, 'Stufen', flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or FLUEGE:
        if name not in FLUEGE:
            sys.exit(f'Unbekannter Flug: {name}. Moeglich: {", ".join(FLUEGE)}')
        baue(name, FLUEGE[name])
