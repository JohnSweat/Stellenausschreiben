"""Prueft die Selbstaehnlichkeit der weiteren Formen. Aufruf in diesem Ordner: python3 -m unittest test_formen"""
import unittest

import mpmath as mp

from formen import FORMEN, coxeter_spirale, kristall_ziel, newton_abbildung, periodischer_punkt, poincare_reihe, ring_abbildung


class FormenTest(unittest.TestCase):
    def test_kreise_der_spirale_beruehren_sich(self):
        faktor, mitte = coxeter_spirale()
        rho = abs(faktor)
        for k in (1, 2, 3):
            self.assertAlmostEqual(abs(mitte * faktor ** k - mitte), 1 + rho ** k, places=5)

    def test_reihe_erfuellt_die_funktionsgleichung(self):
        for abbildung, periode, start in ((newton_abbildung(5), 3, -.4034 + .65952j), (ring_abbildung(2, -.0625), 4, .32307 - .03508j)):
            f, df = abbildung
            z, streckung = periodischer_punkt(f, df, periode, start)
            radius, reihe = poincare_reihe(f, periode, z, streckung)
            w = mp.mpc(radius * .6, radius * .5)
            links = mp.polyval(reihe[::-1], w)
            rechts = mp.polyval(reihe[::-1], w / streckung)
            for _ in range(periode):
                rechts = f(rechts)
            self.assertLess(abs(links - rechts), 1e-7)

    def test_anziehender_punkt_wird_abgelehnt(self):
        f, df = newton_abbildung(3)
        with self.assertRaises(ValueError):
            periodischer_punkt(f, df, 1, 1.01)

    def test_kristall_ziel_kehrt_nach_der_folge_wieder(self):
        folge = '01202'
        ziel = kristall_ziel(folge)
        self.assertAlmostEqual(sum(ziel), 1)
        b = list(ziel)
        for ecke in folge:
            self.assertGreater(b[int(ecke)], .5)
            b = [2 * x - (i == int(ecke)) for i, x in enumerate(b)]
        for x, y in zip(b, ziel):
            self.assertAlmostEqual(x, y, places=9)

    def test_alle_formen_strecken(self):
        for name, (erzeuge, *_) in FORMEN.items():
            with self.subTest(name):
                self.assertGreater(abs(erzeuge().faktor), 2)


if __name__ == '__main__':
    unittest.main()
