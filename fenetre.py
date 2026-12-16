import sqlite3
import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog
from tkinter import ttk
from PIL import Image, ImageDraw, ImageFont, ImageTk
import customtkinter as ctk
from cryptography.exceptions import InvalidTag
from coffre import Coffre


def afficher_coffre(app, genere, copier):
    try:
        coffre = Coffre()
    except (OSError, sqlite3.Error):
        messagebox.showerror("Coffre", "Accès au fichier impossible. Vérifiez le dossier local.", parent=app)
        return
    fen = ctk.CTkToplevel(app)
    fen.title("PasswordLab  /  Mon coffre")
    fen.geometry("680x760")
    fen.minsize(590, 490)
    fen.configure(fg_color="#0F172A")
    fen.transient(app)
    fen.grab_set()
    panneau = ctk.CTkScrollableFrame(fen, fg_color="transparent")
    panneau.pack(fill="both", expand=True, padx=14, pady=10)
    delai = None
    masque = None

    def fermer():
        if delai:
            fen.after_cancel(delai)
        if masque:
            fen.after_cancel(masque)
        coffre.fermer()
        fen.grab_release()
        fen.destroy()

    def activite(event=None):
        nonlocal delai
        if delai:
            fen.after_cancel(delai)
        delai = fen.after(120000, fermer)

    fen.protocol("WM_DELETE_WINDOW", fermer)
    fen.bind("<Escape>", lambda e: fermer())
    fen.bind("<KeyPress>", activite, add="+")
    fen.bind("<ButtonPress>", activite, add="+")
    activite()

    def titre(t):
        ctk.CTkLabel(panneau, text=t, font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=9)

    def champ(nom, secret=False):
        c = ctk.CTkEntry(panneau, placeholder_text=nom, height=37, show="•" if secret else "")
        c.pack(fill="x", pady=4)
        return c

    def bouton(t, action, parent=panneau):
        b = ctk.CTkButton(parent, text=t, command=action, fg_color="#7047D9",
                          hover_color="#5835AD", height=36, width=92)
        b.pack(fill="x", pady=5) if parent is panneau else b.pack(side="left", padx=3, expand=True)
        return b

    def erreur(t):
        messagebox.showerror("Mon coffre", t, parent=fen)

    def ouvrir(event=None):
        valeur = secret.get()
        if coffre.nouveau and (len(valeur.strip()) < 16 or valeur != confirmation.get()):
            erreur("Saisis deux fois la même phrase de 16 caractères minimum.")
            return
        try:
            coffre.ouvrir(valeur)
        except (InvalidTag, ValueError):
            erreur("Mot de passe maître incorrect ou coffre endommagé.")
            return
        except (sqlite3.Error, RuntimeError, MemoryError):
            erreur("Impossible d’ouvrir le coffre. Ferme puis rouvre cette fenêtre.")
            return
        secret.delete(0, "end")
        if confirmation:
            confirmation.delete(0, "end")
        for widget in panneau.winfo_children():
            widget.destroy()
        contenu()

    def contenu():
        nonlocal masque
        from coffre import DOSSIER
        from datetime import date

        edition = None
        tous = "Toutes les catégories"

        def rang():
            cadre = ctk.CTkFrame(panneau, fg_color="transparent")
            cadre.pack(fill="x", pady=4)
            return cadre

        def cacher():
            nonlocal masque
            if masque:
                fen.after_cancel(masque)
                masque = None
            vue.configure(text="")

        def remplir(event=None):
            cacher()

            liste.delete(*liste.get_children())
            groupes = sorted({f[3] for f in coffre.fiches}, key=str.casefold)
            filtre.configure(values=[tous] + groupes)
            if filtre.get() not in groupes:
                filtre.set(tous)
            for i, (s,c,_,g,fav) in sorted(enumerate(coffre.fiches),
                    key=lambda x: (not x[1][4],x[1][0].casefold(),x[1][1])):
                if favoris.get() and not fav:
                    continue
                if filtre.get() not in (tous,g):
                    continue
                if recherche.get().strip().casefold() not in (s+" "+c+" "+g).casefold():
                    continue

                liste.insert("", "end", iid=str(i), image=icone_site(s), text=("★ " if fav else "") + s, values=(c or "—", g))
            etat.configure(text=f"{len(liste.get_children())} fiche(s)   ·   Verrouillage après 2 min d’inactivité")

        def formulaire(i=None):
            nonlocal edition
            edition = i
            for champ_saisie in (site, compte, categorie, mdp):
                champ_saisie.delete(0,"end")
            favori.deselect()
            if i is None:
                mode.configure(text="Nouvelle fiche · le dernier tirage sera enregistré")
                mdp.pack_forget()
                valider.configure(text="Enregistrer")
            else:
                s,c,_,g,fav = coffre.fiches[i]
                for zone, valeur in zip((site,compte,categorie),(s,c,g)):
                    zone.insert(0,valeur)
                if fav:
                    favori.select()
                mode.configure(text="Modification · mot de passe vide = conserver l’ancien")
                mdp.pack(before=commandes, fill="x", pady=4)
                valider.configure(text="Mettre à jour")

        def actualiser():
            formulaire()
            filtre.set(tous)
            recherche.delete(0,"end")
            favoris.deselect()
            remplir()

        def sauver():
            if not site.get().strip() or categorie.get().strip() == tous:
                return erreur("Indique un site et une catégorie différente du filtre général.")
            mot = genere
            if edition is not None:
                mot = mdp.get() or coffre.fiches[edition][2]
                if mdp.get() and not messagebox.askyesno("Modifier", "Remplacer le mot de passe enregistré ?", parent=fen):
                    return
            try:
                coffre.modifier(edition,site.get(),compte.get(),mot,categorie.get(),favori.get())
            except FileExistsError:
                return erreur("Ce compte existe déjà. Sélectionne sa fiche puis Modifier.")
            except (sqlite3.Error,RuntimeError,ValueError):
                return erreur("Écriture impossible. Rouvre le coffre.")
            actualiser()
            etat.configure(text="Fiche enregistrée")

        def agir(action):
            nonlocal masque
            if not liste.selection():
                return erreur("Sélectionne une fiche.")
            i = int(liste.selection()[0])
            s,c,mot,g,fav = coffre.fiches[i]
            cacher()
            try:
                if action == "voir":
                    vue.configure(text=mot)
                    masque = fen.after(10000,cacher)
                elif action == "copier":
                    etat.configure(text="Copié · nettoyage prévu dans 30 secondes" if copier(mot) else "Échec")
                elif action == "modifier":
                    formulaire(i)
                    site.focus_set()
                elif action == "favori":
                    coffre.modifier(i,s,c,mot,g,not fav)
                    if edition == i:
                        favori.deselect() if fav else favori.select()
                    remplir()
                elif messagebox.askyesno("Supprimer", f"Supprimer {s} / {c} ?",parent=fen):
                    coffre.ecrire(coffre.fiches[:i]+coffre.fiches[i+1:])
                    actualiser()
            except (sqlite3.Error,RuntimeError,OSError):
                erreur("Rouvre le coffre avant de continuer.")

        def exporter():
            cacher()
            path = filedialog.asksaveasfilename(parent=fen,defaultextension=".plab",
                    initialfile=f"PasswordLab-{date.today()}.plab",filetypes=[("Coffre chiffré","*.plab")])
            if not path or coffre.cle is None:
                return
            try:
                coffre.sauvegarder(path)
                etat.configure(text="Sauvegarde chiffrée créée")
            except FileExistsError:
                erreur("Choisis un nouveau nom pour préserver la sauvegarde précédente.")
            except OSError:
                erreur("Impossible de sauvegarder dans ce dossier.")

        def importer():
            cacher()
            path = filedialog.askopenfilename(parent=fen,filetypes=[("Coffre chiffré","*.plab")])
            if not path or coffre.cle is None:
                return
            phrase = simpledialog.askstring("Restaurer","Mot de passe maître de la sauvegarde",show="•",parent=fen)
            if not phrase or coffre.cle is None:
                return
            try:
                fiches = coffre.lire(path,phrase)
            except (ValueError,InvalidTag,OSError,MemoryError):
                return erreur("Sauvegarde illisible ou mot de passe incorrect. Aucune modification.")
            if not messagebox.askyesno("Restaurer",
                    f"Remplacer les {len(coffre.fiches)} fiches actuelles par les {len(fiches)} fiches sauvegardées ? "
                    "Une copie chiffrée du coffre actuel sera conservée. Le mot de passe maître actuel reste actif.",
                    parent=fen) or coffre.cle is None:
                return
            try:
                avant = coffre.restaurer(fiches,DOSSIER/"Sauvegardes")
            except (OSError,sqlite3.Error,RuntimeError):
                return erreur("Restauration interrompue. Rouvre le coffre.")
            actualiser()
            messagebox.showinfo("Restauration terminée",f"Copie de l’ancien coffre dans {avant}",parent=fen)

        titre("Mes sites")
        recherche = champ("Rechercher un site, un compte ou une catégorie")
        recherche.bind("<KeyRelease>",remplir)
        filtres = rang()
        filtre = ctk.CTkOptionMenu(filtres,values=[tous],width=218,command=remplir,dynamic_resizing=False)
        filtre.pack(side="left")
        favoris = ctk.CTkSwitch(filtres,text="Favoris uniquement",command=remplir)
        favoris.pack(side="right")
        images = {}

        def icone_site(nom):
            lettre = nom[0].upper()[:1]
            if lettre not in images:
                img = Image.new("RGBA",(26,26))
                dessin = ImageDraw.Draw(img)
                couleur = ["#6151C9","#15685F","#9C4466","#285AA3"][ord(lettre)%4]
                dessin.rounded_rectangle((0,0,25,25),7,fill=couleur)
                try:
                    police = ImageFont.truetype("segoeuib.ttf",15)
                except OSError:
                    police = ImageFont.load_default(size=15)
                dessin.text((13,13),lettre,anchor="mm",font=police,fill="white")
                images[lettre] = ImageTk.PhotoImage(img,master=fen)
            return images[lettre]

        style = ttk.Style(fen)
        style.configure("Sites.Treeview",background="#19273F",foreground="white",
                        fieldbackground="#19273F",rowheight=33,font=("Segoe UI",10))
        style.map("Sites.Treeview",background=[("selected","#6443C3")])
        liste = ttk.Treeview(panneau,columns=("compte","categorie"),height=4,
                             selectmode="browse",style="Sites.Treeview")
        for nom,libelle in [("#0","Site"),("compte","Compte"),("categorie","Catégorie")]:
            liste.heading(nom,text=libelle,anchor="w")
            liste.column(nom,width=148,minwidth=60)
        liste.pack(fill="x",pady=4)
        ascenseur = ttk.Scrollbar(panneau,orient="horizontal",command=liste.xview)
        liste.configure(xscrollcommand=ascenseur.set)
        ascenseur.pack(fill="x")
        liste.bind("<<TreeviewSelect>>",lambda e:cacher())
        actions = rang()
        for nom,action in [("Voir 10 s","voir"),("Copier","copier"),("Modifier","modifier"),
                           ("★ / ☆","favori"),("Supprimer","supprimer")]:
            bouton(nom,lambda a=action:agir(a),actions)
        vue = ctk.CTkLabel(panneau,text="",wraplength=460,font=("Consolas",16))
        vue.pack()
        etat = ctk.CTkLabel(panneau,text="",text_color="#99F6E4")
        etat.pack()
        mode = ctk.CTkLabel(panneau,text="",font=("Segoe UI",15,"bold"))
        mode.pack(anchor="w")
        site = champ("Site · Amazon")
        compte = champ("Compte ou adresse e-mail (facultatif)")
        categorie = champ("Catégorie personnalisée · Achats, Études, Travail…")
        mdp = champ("Nouveau mot de passe facultatif",True)
        commandes = rang()
        favori = ctk.CTkCheckBox(commandes,text="Favori")
        favori.pack(side="left")
        valider = bouton("Enregistrer",sauver,commandes)
        bouton("Nouvelle fiche",formulaire,commandes)
        outils = rang()
        bouton("Sauvegarder",exporter,outils)
        bouton("Restaurer",importer,outils)
        bouton("Verrouiller",fermer,outils)
        actualiser()

    titre("Créer mon coffre" if coffre.nouveau else "Déverrouiller mon coffre")
    ctk.CTkLabel(panneau, wraplength=380, justify="left", text=(
        "Choisis une longue phrase unique de 16 caractères minimum. Sans cette phrase, aucune récupération possible."
        if coffre.nouveau else "Saisis ton mot de passe maître pour accéder aux sites enregistrés."
    )).pack(anchor="w", pady=10)
    secret = champ("Mot de passe maître", True)
    confirmation = champ("Confirmer le mot de passe maître", True) if coffre.nouveau else None
    (confirmation or secret).bind("<Return>", ouvrir)
    bouton("Créer" if coffre.nouveau else "Déverrouiller", ouvrir)
    secret.focus_set()
