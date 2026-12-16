"""PasswordLab 4.3 — génération, analyse et mode terminal."""
import math
import secrets
import string


def demander_longueur():
    while True:
        try:
            longueur = int(input("Quelle longueur souhaitez-vous ? "))
            if longueur > 0:
                return longueur
            print("La longueur doit être positive.")
        except ValueError:
            print("Veuillez entrer un nombre entier.")


def demander_option(question):
    while True:
        reponse = input(question + " (o/n) : ").strip().lower()
        if reponse in ("o", "n"):
            return reponse
        print("Veuillez répondre par o ou n.")


def categories(majuscules, chiffres, speciaux):
    groupes = [string.ascii_lowercase]
    if majuscules == "o":
        groupes.append(string.ascii_uppercase)
    if chiffres == "o":
        groupes.append(string.digits)
    if speciaux == "o":
        groupes.append(string.punctuation)
    return groupes


def construire_caracteres(majuscules, chiffres, speciaux):
    return "".join(categories(majuscules, chiffres, speciaux))


def calculer_longueur_min(majuscules, chiffres, speciaux):
    return len(categories(majuscules, chiffres, speciaux))


def generer_mot_de_passe(longueur, majuscules, chiffres, speciaux):
    groupes = categories(majuscules, chiffres, speciaux)
    if longueur < len(groupes):
        raise ValueError("Longueur insuffisante pour les catégories choisies.")
    caracteres = "".join(groupes)
    # Refaire le tirage si une catégorie obligatoire manque.
    while True:
        mot = "".join(secrets.choice(caracteres) for _ in range(longueur))
        if all(any(c in groupe for c in mot) for groupe in groupes):
            return mot


def compter(longueur, groupes):
    """Inclusion-exclusion sur les groupes disjoints de notre alphabet."""
    from itertools import combinations
    total = sum(map(len, groupes))
    nombre = 0
    for k in range(len(groupes) + 1):
        for exclus in combinations(groupes, k):
            restants = total - sum(map(len, exclus))
            nombre += (-1)**k * restants**longueur
    return nombre


def analyser(longueur, options):
    groupes = categories(*options)
    if not len(groupes) <= longueur <= 64:
        raise ValueError("Longueur incompatible")
    # Les tirages rejetés laissent une distribution uniforme sur les mots valides.
    bits = math.log2(compter(longueur, groupes))
    score = min(100, int(bits))
    niveau = ("Très faible" if bits < 40 else "Faible" if bits < 60 else
              "Moyenne" if bits < 80 else "Forte" if bits < 100 else "Très forte")
    cible = longueur
    while compter(cible, groupes) < 2**100:
        cible += 1
    if cible > longueur:
        conseil = (f"Avec ces options, passez à {cible} caractères pour atteindre "
                   "la cible pédagogique de 100 bits.")
    else:
        conseil = "Cible de 100 bits atteinte. Utilisez un mot de passe différent par compte."
    return bits, score, niveau, conseil


if __name__ == "__main__":
    n = demander_longueur()
    choix = [demander_option(q) for q in ("Majuscules ?", "Chiffres ?", "Symboles ?")]
    while not calculer_longueur_min(*choix) <= n <= 64:
        print("Respectez le nombre de catégories et la limite de 64 caractères.")
        n = demander_longueur()
    print(generer_mot_de_passe(n, *choix))
    bits, score, niveau, conseil = analyser(n, choix)
    print(f"{bits:.2f} bits · {score}/100 · {niveau}", conseil, sep="\n")
