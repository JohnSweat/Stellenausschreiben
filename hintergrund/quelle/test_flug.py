"""Prueft die Bahnen der Fraktalfluege. Aufruf in diesem Ordner: python3 -m unittest test_flug"""
import unittest

import numpy as np

from flug import FLUEGE, bahn_zu, farbtabellen, rechne, rechne_stufe


def fluchtzahl_direkt(c: complex, schritte: int) -> int:
    z = 0j
    for n in range(1, schritte + 1):
        z = z * z + c
        if abs(z) > 100:
            return n
    return -1


class FlugTest(unittest.TestCase):
    def test_umlauf_ist_geschlossen(self):
        for name, flug in FLUEGE.items():
            with self.subTest(name):
                umlauf = bahn_zu(flug).umlauf
                self.assertEqual(umlauf[0], 0)
                self.assertLess(abs(umlauf[-1] ** 2 + umlauf[1]), 1e-12)

    def test_am_ende_steht_wieder_die_ganze_menge(self):
        for name, flug in FLUEGE.items():
            with self.subTest(name):
                bahn = bahn_zu(flug)
                anfang = rechne_stufe(bahn, 0, 96, 54, 6000)[0] < 0
                ende = rechne_stufe(bahn, bahn.stufen, 96, 54, 60 * flug.periode)[0] < 0
                self.assertGreater(anfang.mean(), .1)
                self.assertLess((anfang != ende).mean(), .01)

    def test_abweichung_ergibt_dasselbe_wie_direkte_rechnung(self):
        bahn = bahn_zu(FLUEGE['glut'])
        dc = np.array([.4 + .3j, -.9 + .5j, -2 + 0j, .02 + .01j, -.3 + 0j])
        schnell = rechne(bahn.umlauf, dc, 1e-3, 400)[0]
        for wert, c in zip(schnell, dc + bahn.umlauf[1]):
            direkt = fluchtzahl_direkt(c, 400)
            self.assertEqual(wert < 0, direkt < 0)
            if direkt > 0:
                self.assertTrue(direkt <= wert <= direkt + 1)

    def test_farbtabellen(self):
        for flug in FLUEGE.values():
            tabellen = farbtabellen(flug.farben)
            self.assertGreater(tabellen['hell'].mean(), tabellen['dunkel'].mean())
            sprung = np.abs(np.diff(tabellen['dunkel'], axis=0, append=tabellen['dunkel'][:1])).max()
            self.assertLess(sprung, .12)


if __name__ == '__main__':
    unittest.main()
