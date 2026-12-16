"""Coffre local. Seuls le sel et les paramètres de format sont publics."""
import json
import os
import sqlite3
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

DOSSIER = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "PasswordLab"
CHEMIN = DOSSIER / "coffre.db"
FORMAT = b"PasswordLab-v1"


NOUVEAU = b"PasswordLab-v2"
MAGIC = b"PLAB43!"

def decoder(cle, bloc):
    if len(bloc) < 28:
        raise ValueError()
    format_aad = NOUVEAU if bloc.startswith(MAGIC) else FORMAT
    if format_aad == NOUVEAU:
        bloc = bloc[len(MAGIC):]
    donnees = json.loads(cle.decrypt(bloc[:12], bloc[12:], format_aad))
    if not isinstance(donnees, list):
        raise ValueError()
    for f in donnees:
        if not isinstance(f, list) or len(f) not in (3,5):
            raise ValueError()
        if len(f) == 3:
            f.extend(["Sans catégorie", False])
        if not all(isinstance(s,str) for s in f[:4]) or not isinstance(f[4],bool):
            raise ValueError()
    return donnees

class Coffre:
    def __init__(self, chemin=CHEMIN):
        self.cle = None
        chemin.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(chemin, timeout=2)
        self.db.execute("CREATE TABLE IF NOT EXISTS coffre(id INTEGER PRIMARY KEY, sel BLOB, contenu BLOB)")
        self.nouveau = self.db.execute("SELECT id FROM coffre WHERE id=1").fetchone() is None

    def ouvrir(self, secret):
        ligne = self.db.execute("SELECT sel, contenu FROM coffre WHERE id=1").fetchone()
        if self.nouveau != (ligne is None):
            raise RuntimeError("Coffre modifié")
        sel = os.urandom(16) if self.nouveau else ligne[0]
        if self.nouveau and len(secret.strip()) < 16:
            raise ValueError("Phrase trop courte")
        cle = AESGCM(Scrypt(salt=sel, length=32, n=2**17, r=8, p=1).derive(secret.encode()))
        if self.nouveau:
            bloc = self.chiffrer(cle, [])
            with self.db:
                self.db.execute("INSERT INTO coffre VALUES(1,?,?)", (sel, bloc))
        else:
            bloc = ligne[1]
        fiches = decoder(cle, bloc)
        self.sel = sel
        self.cle, self.bloc, self.fiches = cle, bloc, fiches
        self.nouveau = False

    @staticmethod
    def chiffrer(cle, fiches):
        nonce = os.urandom(12)
        return MAGIC + nonce + cle.encrypt(nonce, json.dumps(fiches).encode(), NOUVEAU)

    def ecrire(self, fiches):
        bloc = self.chiffrer(self.cle, fiches)
        with self.db:
            # Empêche deux fenêtres de remplacer silencieusement les modifications.
            if self.db.execute("UPDATE coffre SET contenu=? WHERE id=1 AND contenu=?",
                               (bloc, self.bloc)).rowcount != 1:
                raise RuntimeError("Coffre modifié")
        self.bloc, self.fiches = bloc, fiches

    def enregistrer(self, site, compte, mdp, remplacer=False):
        site, compte = site.strip(), compte.strip()
        if not site or not mdp:
            raise ValueError("Site ou mot de passe vide")
        cible = (site.casefold(), compte)
        autres = [f for f in self.fiches if (f[0].casefold(), f[1]) != cible]
        if len(autres) != len(self.fiches) and not remplacer:
            raise FileExistsError()
        self.ecrire(autres + [[site, compte, mdp, "Sans catégorie", False]])

    def fermer(self):
        self.cle, self.fiches = None, []
        self.db.close()

    def modifier(self, index, site, compte, mot, categorie, favori):
        site, compte = site.strip(), compte.strip()
        if not site or not mot:
            raise ValueError()
        for i, f in enumerate(self.fiches):
            if i != index and (site.casefold(), compte) == (f[0].casefold(), f[1]):
                raise FileExistsError()
        fiches = self.fiches.copy()
        entree = [site, compte, mot, categorie.strip() or "Sans catégorie", bool(favori)]
        if index is None:
            fiches.append(entree)
        else:
            fiches[index] = entree
        self.ecrire(fiches)

    def sauvegarder(self, fichier):
        # Création exclusive : ne jamais écraser une sauvegarde précédente.
        with open(fichier, "xb") as flux:
            flux.write(MAGIC + self.sel + self.chiffrer(self.cle, self.fiches))
            flux.flush()
            os.fsync(flux.fileno())

    @staticmethod
    def lire(fichier, phrase):
        with open(fichier, "rb") as flux:
            if flux.read(len(MAGIC)) != MAGIC:
                raise ValueError()
            sel = flux.read(16)
            bloc = flux.read()
        if len(sel) != 16 or not bloc.startswith(MAGIC):
            raise ValueError()
        cle = AESGCM(Scrypt(salt=sel, length=32, n=2**17, r=8, p=1).derive(phrase.encode()))
        return decoder(cle, bloc)

    def restaurer(self, fiches, dossier):
        from datetime import datetime
        dossier.mkdir(exist_ok=True, parents=True)
        avant = dossier / datetime.now().strftime("avant-restauration-%Y%m%d-%H%M%S-%f.plab")
        self.sauvegarder(avant)
        self.ecrire(fiches)
        return avant
