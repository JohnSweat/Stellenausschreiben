"""Baut weitere Formen fuer den endlosen Flug: ../kugeln.js, ../faecher.js, ../perlen.js, ../ketten.js, ../kristalle.js.
Aufruf in diesem Ordner: python3 formen.py [name ...]  (braucht numpy, pillow, mpmath und playwright mit Chromium;
CHROMIUM=pfad waehlt einen anderen Browser)
Test: python3 -m unittest test_formen

Jede Form ist um ihr Ziel genau selbstaehnlich. Der Browser rechnet sie mit features/fraktalformen.js.
Hier entstehen die festen Werte dafuer, die Farben und zwei stehende Bilder (im Browser aufgenommen)."""
import base64
import json
import math
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import mpmath as mp

from flug import WEITE, farbtabellen

WURZEL = Path(__file__).resolve().parents[2]
GLIEDER = 20            # Laenge der Potenzreihe, wie im Shader
Abbildung = Callable[[mp.mpc], mp.mpc]


@dataclass(frozen=True)
class Form:
    form: str               # Name im Shader
    faktor: complex         # Mal faktor ergibt dasselbe Bild
    phase: float            # Farbversatz dabei
    von: float              # groesster Massstab, bei dem gerechnet wird
    dichte: float
    ganz: dict[str, int]
    werte: dict[str, tuple[int, list[float]]]   # Zahlen je Eintrag (1 bis 3), Werte


# ---- Rationale Abbildungen ----
def newton_abbildung(grad: int) -> tuple[Abbildung, Abbildung]:
    """Newton-Verfahren fuer z^grad = 1 und seine Ableitung."""
    return (lambda z: ((grad - 1) * z ** grad + 1) / (grad * z ** (grad - 1)),
            lambda z: (grad - 1) * (z ** grad - 1) / (grad * z ** grad))


def ring_abbildung(grad: int, lam: complex) -> tuple[Abbildung, Abbildung]:
    """z^grad + lam / z^grad und ihre Ableitung. Die Julia-Menge besteht aus Ringen und Loechern."""
    return (lambda z: z ** grad + lam / z ** grad,
            lambda z: grad * (z ** grad - lam / z ** grad) / z)


def periodischer_punkt(f: Abbildung, df: Abbildung, periode: int, start: complex) -> tuple[mp.mpc, mp.mpc]:
    """Punkt, der nach "periode" Schritten wiederkehrt, und der Faktor, mit dem sich seine Umgebung dabei streckt."""
    z = mp.mpc(start)
    for _ in range(80):
        y, streckung = z, mp.mpc(1)
        for _ in range(periode):
            streckung *= df(y)
            y = f(y)
        schritt = (y - z) / (streckung - 1)
        z -= schritt
        if abs(schritt) < mp.mpf(10) ** -45:
            if abs(streckung) <= 1:
                raise ValueError('Der Punkt stoesst nicht ab')
            return z, streckung
    raise ValueError('Kein periodischer Punkt gefunden')


def poincare_reihe(f: Abbildung, periode: int, z: mp.mpc, streckung: mp.mpc) -> tuple[float, list[complex]]:
    """Radius und Reihe P mit P(0) = z und P(streckung * w) = f^periode(P(w)); Koeffizienten aus Werten auf einem Kreis."""
    proben, runden = 64, int(mp.ceil(25 / mp.log10(abs(streckung))))

    def p(w: mp.mpc) -> mp.mpc:
        y = z + w / streckung ** runden
        for _ in range(periode * runden):
            y = f(y)
        return y

    radius = mp.mpf('0.05')
    for _ in range(40):
        werte = [p(radius * mp.expjpi(mp.mpf(2 * k) / proben)) for k in range(proben)]
        glieder = [sum(werte[k] * mp.expjpi(-mp.mpf(2 * k * j) / proben) for k in range(proben)) / proben for j in range(GLIEDER)]
        if max(map(abs, glieder[-4:])) < 1e-9 and max(abs(y - z) for y in werte) < .4:
            return float(radius * .8), [complex(g / radius ** j) for j, g in enumerate(glieder)]
        radius *= mp.mpf('.7')
    raise ValueError('Die Reihe wird nicht klein genug')


def rational(newton: bool, grad: int, lam: complex, periode: int, start: complex, dichte: float) -> Form:
    f, df = newton_abbildung(grad) if newton else ring_abbildung(grad, lam)
    z, streckung = periodischer_punkt(f, df, periode, start)
    radius, reihe = poincare_reihe(f, periode, z, streckung)
    faktor = complex(streckung)
    return Form('rational', faktor, dichte * periode, .12, dichte, dict(newton=int(newton), grad=grad, periode=periode), dict(
        reihe=(2, [x for g in reihe for x in (g.real, g.imag)]), faktor=(2, [faktor.real, faktor.imag]),
        **{'lambda': (2, [lam.real, lam.imag])}, radius=(1, [radius])))


# ---- Kreise und Dreiecke ----
def coxeter_spirale() -> tuple[complex, float]:
    """Faktor und Mittenabstand der Kreisfolge, in der jeder Kreis die drei davor beruehrt."""
    gold = (1 + math.sqrt(5)) / 2
    rho = gold + math.sqrt(gold)

    def abstand(winkel: float, k: int) -> float:
        return (1 + rho ** k) / abs((rho * complex(math.cos(winkel), math.sin(winkel))) ** k - 1)

    winkel = float(mp.findroot(lambda t: abstand(float(t), 1) - abstand(float(t), 2), (2.2, 2.3), solver='secant', tol=1e-12))
    return rho * complex(math.cos(winkel), math.sin(winkel)), abstand(winkel, 1)


def kugeln(dichte: float) -> Form:
    faktor, mitte = coxeter_spirale()
    return Form('kugeln', faktor, -dichte * math.log2(abs(faktor)), .35, dichte, {}, dict(faktor=(2, [faktor.real, faktor.imag]), mitte=(1, [mitte])))


def kristall_ziel(folge: str) -> list[float]:
    """Punkt im Sierpinski-Dreieck, dessen Ecken-Folge sich ohne Ende wiederholt (Abstaende zu den Seiten, Summe 1)."""
    n = len(folge)
    return [sum(2. ** -(i + 1) for i, ecke in enumerate(folge) if ecke == e) / (1 - 2. ** -n) for e in '012']


def kristalle(folge: str, dichte: float) -> Form:
    grob = 2. ** 5         # Das aeusserste Dreieck ist viel groesser als die Sicht, sein Rand kommt nie ins Bild
    return Form('kristalle', complex(2 ** len(folge)), dichte * len(folge), 1. / 2 ** len(folge), dichte, {}, dict(ziel=(3, kristall_ziel(folge)), grob=(1, [grob])))


# name -> (Form, Stufe fuer das stehende Bild, Umlauf der Farben in Sekunden, Farben)
FORMEN: dict[str, tuple[Callable[[], Form], float, int, str]] = {
    'kugeln': (lambda: kugeln(.31), 1.4, 22, '#12204a #1d5f9e #35b3b8 #bfeec2 #fff0b8 #ff9f6b #d8436f #5d2068'),
    'faecher': (lambda: rational(True, 5, 0, 3, -.4034 + .65952j, .17), 1.5, 24, '#0d2b1f #17694a #58b368 #e6f2a2 #ffd45e #f2784b #c22f5b #471540'),
    'perlen': (lambda: rational(False, 2, -.0625, 4, .32307 - .03508j, .21), 1.5, 24, '#10122b #20406f #3c8fc0 #b9ecf0 #fff4e0 #f3b8a0 #c46a86 #4b2a5c'),
    'ketten': (lambda: rational(False, 3, -.012, 3, .45717 - .74592j, .23), 1.5, 24, '#1a1210 #5c2a1a #b8612c #f0b75a #fdf1cf #8fd0c0 #2f8a8c #143c4c'),
    'kristalle': (lambda: kristalle('01202', .15), 1.5, 26, '#0a1836 #1c4c8c #2f9fd8 #7fe6ec #e4fff4 #f3a8e0 #8a5cd8 #2e1f6e'),
}


# ---- Ausgabe ----
def stehende_bilder(name: str, daten: dict) -> dict[str, str]:
    """Nimmt die Form mit dem echten Shader auf, fuer Browser ohne WebGL 2."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
        seite = browser.new_page(viewport=dict(width=960, height=540), reduced_motion='reduce')
        for datei in ('fraktalformen', 'fraktalflug', 'hintergrund'):
            seite.add_script_tag(path=str(WURZEL / 'features' / f'{datei}.js'))
        bilder = {s: seite.evaluate('''async ([bild, stimmung]) => {
            const c = document.createElement('canvas');
            c.style.cssText = 'position:fixed;left:0;top:0;width:960px;height:540px';
            document.body.append(c);
            const lauf = await ccStart(c, bild, {stimmung});
            lauf.zeichne(0);
            const url = c.toDataURL('image/jpeg', .72);
            lauf.stopp(); c.remove();
            return url;
        }''', [daten, s]) for s in ('dunkel', 'hell')}
        browser.close()
    bau = Path('bau')
    bau.mkdir(exist_ok=True)
    for stimmung, url in bilder.items():
        (bau / f'flug-{name}-{stimmung}.jpg').write_bytes(base64.b64decode(url.split(',')[1]))
    return bilder


def baue(name: str) -> None:
    erzeuge, szene, sek, farben = FORMEN[name]
    form = erzeuge()
    daten = dict(flug=1, form=form.form, stimmungen=['dunkel', 'hell'], pos=[.5, .5], weite=WEITE, stufen=1, faktor=.5, drehung=0, szene=szene, sek=sek, dichte=form.dichte,
                 lupe=dict(faktor=[form.faktor.real, form.faktor.imag], phase=form.phase, von=form.von), ganz=form.ganz,
                 werte={n: dict(teile=t, zahlen=z) for n, (t, z) in form.werte.items()},
                 farben={s: [[round(x * 255) for x in f] for f in t.tolist()] for s, t in farbtabellen(farben).items()})
    daten['still'] = stehende_bilder(name, daten)
    text = f'(window.CC_BILDER=window.CC_BILDER||{{}}).{name}={json.dumps(daten, separators=(",", ":"))};\n'
    (WURZEL / 'hintergrund' / f'{name}.js').write_text(text)
    print(name, len(text) // 1000, 'KB, Faktor', round(abs(form.faktor), 2), flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or FORMEN:
        if name not in FORMEN:
            sys.exit(f'Unbekannte Form: {name}. Moeglich: {", ".join(FORMEN)}')
        baue(name)
