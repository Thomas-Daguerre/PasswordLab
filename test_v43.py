import os
import json
import tempfile
import unittest
from pathlib import Path
from cryptography.exceptions import InvalidTag
from coffre import Coffre, FORMAT


class Migration(unittest.TestCase):
    def test_cycle(self):
        with tempfile.TemporaryDirectory() as dossier:
            d = Path(dossier)
            secret = "Phrase de test ancienne"
            a = Coffre(d/"test.db")
            a.ouvrir(secret)
            iv = os.urandom(12)
            legacy = [["Amazon","compte","ancien secret"]]
            blob = iv + a.cle.encrypt(iv,json.dumps(legacy).encode(),FORMAT)
            with a.db:
                a.db.execute("UPDATE coffre SET contenu=?",(blob,))
            a.fermer()
            a = Coffre(d/"test.db")
            a.ouvrir(secret)
            self.assertEqual(a.fiches[0],legacy[0]+["Sans catégorie",False])
            a.modifier(0,"Amazon","perso","ancien secret","Achats",True)
            a.modifier(None,"École","test","fictif","Études",False)
            with self.assertRaises(FileExistsError):
                a.modifier(1,"Amazon","perso","xyz","test",True)
            a.fermer()
            a = Coffre(d/"test.db")
            a.ouvrir(secret)
            self.assertEqual(a.fiches[0][3:],["Achats",True])
            f = d/"export.plab"
            a.sauvegarder(f)
            with self.assertRaises(FileExistsError):
                a.sauvegarder(f)
            self.assertNotIn(b"Achats",f.read_bytes())
            with self.assertRaises(InvalidTag):
                a.lire(f,"mauvaise phrase")
            copie = bytearray(f.read_bytes())
            copie[-1] ^= 1
            (d/"faux").write_bytes(copie)
            with self.assertRaises(InvalidTag):
                a.lire(d/"faux",secret)
            b = Coffre(d/"autre.db")
            phrase = "seconde phrase de test"
            b.ouvrir(phrase)
            b.modifier(None,"Avant","","mot","Archives",False)
            chemin = b.restaurer(b.lire(f,secret),d/"copies")
            self.assertEqual(b.lire(chemin,phrase)[0][0],"Avant")
            b.fermer()
            b = Coffre(d/"autre.db")
            b.ouvrir(phrase)
            self.assertEqual(b.fiches,a.fiches)
            a.fermer()
            b.fermer()
