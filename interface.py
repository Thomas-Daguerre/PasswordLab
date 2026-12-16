"""Interface de PasswordLab 4.3. Lancer avec py interface.py."""
import tkinter as tk
import customtkinter as ctk
import main as moteur
from icones import icone
from fenetre import afficher_coffre
from PIL import ImageTk

VIOLET = "#7C3AED"
CLAIR = "#C4B5FD"
FOND = "#0F172A"
CARTE = "#1E293B"
GRIS = "#334155"
COULEURS = {
    "Très faible": "#F87171", "Faible": "#FB923C",
    "Moyenne": "#FACC15", "Forte": "#4ADE80", "Très forte": "#34D399"
}


def lancer():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.title("PasswordLab • v4.3")
    app.geometry("960x725")
    app.minsize(440, 460)
    app.configure(fg_color=FOND)
    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    resultat = tk.StringVar(master=app)
    cache = nettoyage = copie = dernier = retour = None
    logo = ImageTk.PhotoImage(icone("lock"))
    app.iconphoto(True, logo)

    def image(nom, taille=18):
        return ctk.CTkImage(light_image=icone(nom), size=(taille, taille))

    # Ces deux attributs internes correspondent à CustomTkinter 5.2.2.
    def ajuster_barre(event):
        cadre = page._parent_canvas
        barre_page = page._scrollbar
        if page.winfo_reqheight() > cadre.winfo_height():
            if not barre_page.winfo_manager():
                barre_page.grid()
        elif barre_page.winfo_manager():
            barre_page.grid_remove()

    page.bind("<Configure>", ajuster_barre, add="+")
    page._parent_canvas.bind("<Configure>", ajuster_barre, add="+")

    def options():
        return round(curseur.get()), tuple(case.get() for case in cases)

    def signaler():
        changement = dernier != options()
        statut.configure(text="Réglages modifiés · générez à nouveau" if changement
                         else "Analyse du dernier mot de passe",
                         text_color="#FBBF24" if changement else "#AABAD1")

    def modifier_longueur(valeur):
        longueur_label.configure(text=f"{round(valeur)} caractères")
        signaler()

    def effacer():
        nonlocal copie, nettoyage
        try:
            if copie and app.clipboard_get() == copie:
                app.clipboard_clear()
        except tk.TclError:
            pass
        copie = nettoyage = None

    def fermer():
        effacer()
        app.destroy()

    def confirmer():
        nonlocal retour
        bouton_copie.configure(text="Copier", fg_color=VIOLET)
        retour = None

    def copier(mot=None):
        nonlocal nettoyage, copie, retour
        succes = False
        try:
            app.clipboard_clear()
            copie = resultat.get() if mot is None else mot
            app.clipboard_append(copie)
            succes = True
            if nettoyage is not None:
                app.after_cancel(nettoyage)
            nettoyage = app.after(30000, effacer)
            bouton_copie.configure(text="Copié !", fg_color="#047857")
        except tk.TclError:
            bouton_copie.configure(text="Échec")
        if retour is not None:
            app.after_cancel(retour)
        retour = app.after(2000, confirmer)
        return succes

    def masquer():
        nonlocal cache
        if cache is not None:
            app.after_cancel(cache)
            cache = None
        champ.configure(show="•")
        visibilite.configure(text="Afficher")

    def basculer():
        nonlocal cache
        if cache is None:
            champ.configure(show="")
            visibilite.configure(text="Masquer")
            cache = app.after(10000, masquer)
        else:
            masquer()

    def generer():
        nonlocal dernier
        dernier = options()
        longueur, choix = dernier
        resultat.set(moteur.generer_mot_de_passe(longueur, *choix))
        masquer()
        signaler()
        if retour is not None:
            app.after_cancel(retour)
            confirmer()
        bits, score, niveau, conseil = moteur.analyser(longueur, choix)
        couleur = COULEURS[niveau]
        barre.configure(progress_color=couleur)
        barre.set(score / 100)
        bilan.configure(text=f"{niveau}  •  {score}/100", text_color=couleur)
        taille = len(moteur.construire_caracteres(*choix))
        details.configure(text=f"{longueur} caractères  ·  Alphabet de {taille} signes")
        entropie.configure(text=f"Entropie : {bits:.2f} bits")
        recommandations.configure(text=conseil)

    def texte(parent, contenu, taille=14, couleur="#E2E8F0", gras=False):
        return ctk.CTkLabel(parent, text=contenu, text_color=couleur,
                            font=("Segoe UI", taille, "bold" if gras else "normal"))

    def ligne(parent):
        cadre = ctk.CTkFrame(parent, fg_color="transparent")
        cadre.pack(fill="x", padx=18, pady=6)
        return cadre

    def carte(parent):
        return ctk.CTkFrame(parent, fg_color="#182339", corner_radius=18,
                            border_width=1, border_color="#2B3952")

    def bouton(parent, titre, action, couleur=GRIS):
        return ctk.CTkButton(parent, text=titre, command=action, width=100,
                             height=40, corner_radius=10, fg_color=couleur,
                             hover_color="#51468D", font=("Segoe UI", 14, "bold"))

    # En-tête et résultat
    entete = ligne(page)
    ctk.CTkLabel(entete, text="", image=image("lock", 34)).pack(side="left", padx=(0,10))
    texte(entete, "PasswordLab", 26, "#F8FAFC", True).pack(side="left", pady=6)
    texte(entete, "●  Local   /   v4.3", 13, "#5EEAD4").pack(side="right")
    sortie = carte(page)
    sortie.pack(fill="x", padx=16, pady=6)
    texte(sortie, "MOT DE PASSE", 12, CLAIR, True).pack(anchor="w", padx=20, pady=(10, 0))
    zone = ligne(sortie)
    champ = ctk.CTkEntry(zone, textvariable=resultat, state="readonly", show="•",
                         height=46, font=("Consolas", 19), fg_color=FOND,
                         border_color="#475569", border_width=1, width=100)
    champ.pack(fill="x", expand=True)
    statut = texte(sortie, "", 13)
    statut.pack(anchor="w", padx=20)
    actions = ligne(sortie)
    visibilite = bouton(actions, "Afficher", basculer)
    visibilite.configure(image=image("eye"))
    visibilite.pack(side="left", pady=(0, 6))
    def mon_coffre():
        masquer()
        afficher_coffre(app, resultat.get(), copier)

    bouton(actions, "Mon coffre", mon_coffre, "#51468D").pack(side="left", expand=True)
    bouton_copie = bouton(actions, "Copier", copier, VIOLET)
    bouton_copie.configure(image=image("copy"))
    bouton_copie.pack(side="right", pady=(0, 6))

    # Réglages et analyse utilisent la grille du même conteneur.
    grille = ctk.CTkFrame(page, fg_color="transparent")
    grille.pack(fill="x", padx=16, pady=8)
    gauche, droite = carte(grille), carte(grille)
    texte(gauche, "Réglages", 19, gras=True).pack(anchor="w", padx=20, pady=(16, 5))
    longueur_label = texte(gauche, "16 caractères", 16, CLAIR, True)
    longueur_label.pack(anchor="w", padx=20)
    curseur = ctk.CTkSlider(gauche, from_=4, to=64, number_of_steps=60,
                            command=modifier_longueur, progress_color="#9977FF",
                            button_color=CLAIR, button_hover_color="#A78BFA")
    curseur.set(16)
    curseur.pack(fill="x", padx=20, pady=10)
    cases = []
    for nom, exemple in [("Majuscules", "A–Z"), ("Chiffres", "0–9"),
                         ("Symboles", "!@#$")]:
        rang = ligne(gauche)
        case = ctk.CTkSwitch(rang, text=nom, onvalue="o", offvalue="n",
                             progress_color=VIOLET, font=("Segoe UI", 15))
        case.select()
        case.configure(command=signaler)
        case.pack(side="left")
        cases.append(case)
        texte(rang, exemple, 13, CLAIR).pack(side="right")
    texte(gauche, "Minuscules toujours incluses", 13, "#AABAD1").pack(anchor="w", padx=20)
    bouton(gauche, "↻   Générer un mot de passe", generer, VIOLET).pack(
        side="bottom", fill="x", padx=18, pady=16)

    texte(droite, "Analyse de sécurité", 19, gras=True).pack(anchor="w", padx=20, pady=(16, 5))
    bilan = texte(droite, "", 20, gras=True)
    bilan.pack(anchor="w", padx=20)
    barre = ctk.CTkProgressBar(droite, height=10, fg_color=GRIS)
    barre.pack(fill="x", padx=20, pady=12)
    details = texte(droite, "")
    details.pack(anchor="w", padx=20)
    entropie = texte(droite, "", 15, CLAIR, True)
    entropie.pack(anchor="w", padx=20)
    ctk.CTkFrame(droite, height=1, fg_color=GRIS).pack(fill="x", padx=20, pady=12)
    texte(droite, "Conseils", 16, gras=True).pack(anchor="w", padx=20)
    recommandations = ctk.CTkLabel(droite, text="", justify="left", anchor="w",
                                    wraplength=310, font=("Segoe UI", 14),
                                    text_color="#CBD5E1")
    recommandations.pack(fill="x", padx=20, pady=(4, 16))
    texte(page, "Ctrl+G   Générer     •     Ctrl+Maj+C   Copier     •     Échap   Masquer", 12,
          "#AABAD1").pack(pady=5)

    # Une seule colonne lorsque la fenêtre devient étroite.
    disposition = None

    def adapter(event):
        nonlocal disposition
        large = event.width >= 780 * app.winfo_fpixels("1i") / 96
        if large == disposition:
            return
        disposition = large
        grille.columnconfigure(0, weight=1, uniform="col")
        grille.columnconfigure(1, weight=int(large), uniform="col" if large else "")
        gauche.grid(row=0, column=0, sticky="nsew", padx=(0, 7 if large else 0))
        droite.grid(row=0 if large else 1, column=int(large), sticky="nsew",
                    padx=(7 if large else 0, 0), pady=(0 if large else 12, 0))

    gauche.grid(row=0, column=0, sticky="nsew")
    droite.grid(row=1, column=0, sticky="nsew")
    grille.bind("<Configure>", adapter, add="+")
    app.bind("<Escape>", lambda event: masquer())
    app.bind("<Control-g>", lambda e: generer())
    app.bind("<Control-Shift-C>", lambda e: copier())
    app.protocol("WM_DELETE_WINDOW", fermer)
    generer()
    app.mainloop()


if __name__ == "__main__":
    lancer()
