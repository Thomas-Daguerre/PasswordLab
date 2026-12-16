import itertools
import math
import unittest
from unittest.mock import MagicMock, patch
import main


class Tests(unittest.TestCase):
    def test_comptage(self):
        for groupes in [["ab"], ["ab","c"], ["a","b","cd"]]:
            for n in range(1,7):
                attendu = sum(all(set(mot).intersection(g) for g in groupes)
                              for mot in itertools.product("".join(groupes), repeat=n))
                self.assertEqual(main.compter(n, groupes), attendu)

    def test_minimum(self):
        self.assertEqual(main.compter(4, main.categories("o","o","o")), 24*26*26*10*32)
        with self.assertRaises(ValueError):
            main.generer_mot_de_passe(3,"o","o","o")

    def test_488_configurations(self):
        for options in itertools.product("on", repeat=3):
            precedent = 0
            groupes = main.categories(*options)
            for n in range(4,65):
                mot = main.generer_mot_de_passe(n, *options)
                self.assertEqual(len(mot), n)
                self.assertTrue(set(mot) <= set("".join(groupes)))
                self.assertTrue(all(set(mot).intersection(g) for g in groupes))
                bits, score, niveau, conseil = main.analyser(n, options)
                self.assertGreater(bits, precedent)
                self.assertLessEqual(bits, n*math.log2(sum(map(len,groupes)))+1e-10)
                self.assertEqual(score, min(100, int(bits)))
                self.assertTrue(niveau and conseil)
                precedent = bits

    def test_actions_simulees(self):
        import interface
        app = MagicMock()
        commandes = {}
        def bouton(*args, **kw):
            commandes[kw["text"]] = kw["command"]
            return MagicMock()
        with patch.object(interface, "ctk") as c, patch.object(interface, "tk") as tk, patch.object(interface, "ImageTk"):
            c.CTk.return_value = app
            c.CTkButton.side_effect = bouton
            c.CTkSlider.return_value.get.return_value = 16
            c.CTkSwitch.return_value.get.return_value = "o"
            tk.StringVar.return_value.get.return_value = "exemple-test"
            interface.lancer()
            commandes["Afficher"]()
            self.assertEqual(app.after.call_args.args[0],10000)
            app.after.call_args.args[1]()
            self.assertEqual(c.CTkEntry.return_value.configure.call_args.kwargs["show"], "•")
            for contenu in ["autre", "exemple-test"]:
                commandes["Copier"]()
                effacer = app.after.call_args_list[-2].args
                self.assertEqual(effacer[0],30000)
                app.clipboard_get.return_value = contenu
                app.clipboard_clear.reset_mock()
                effacer[1]()
                self.assertEqual(app.clipboard_clear.called, contenu=="exemple-test")




class TestCoffre(unittest.TestCase):
    def test_persistance(self):
        from coffre import Coffre
        from cryptography.exceptions import InvalidTag
        from tempfile import TemporaryDirectory
        from pathlib import Path
        secret = "une phrase de test uniquement"
        with TemporaryDirectory() as dossier:
            fichier = Path(dossier)/"test.db"
            c = Coffre(fichier)
            c.ouvrir(secret)
            c.enregistrer("Amazon","perso","test12345")
            c.enregistrer("Amazon","travail","deuxieme")
            with self.assertRaises(FileExistsError):
                c.enregistrer("amazon","perso","autre")
            c.fermer()
            for chaine in (b"Amazon",b"perso",b"test12345",secret.encode()):
                self.assertNotIn(chaine,fichier.read_bytes())
            c = Coffre(fichier)
            with self.assertRaises(InvalidTag):
                c.ouvrir("incorrect")
            c.ouvrir(secret)
            self.assertEqual(c.fiches[0][2],"test12345")
            autre = Coffre(fichier)
            autre.ouvrir(secret)
            c.enregistrer("Amazon","perso","autre",True)
            with self.assertRaises(RuntimeError):
                autre.ecrire([])
            autre.fermer()
            c.ecrire(c.fiches[1:])
            c.fermer()
            c = Coffre(fichier)
            c.ouvrir(secret)
            self.assertEqual(c.fiches,[["Amazon","perso","autre","Sans catégorie",False]])
            c.fermer()

if __name__ == "__main__":
    unittest.main()
