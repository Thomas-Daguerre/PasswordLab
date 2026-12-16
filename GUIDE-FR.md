# PasswordLab 4.3 pour Windows

## Installation
Ferme les anciennes versions. Si un coffre existe, copie d’abord le dossier %LOCALAPPDATA%\PasswordLab dans un emplacement privé. Garde cette copie. Extrais le ZIP dans un nouveau dossier, puis double-clique sur Construire.cmd. Avec Python 3.14 et Internet, ce script installe les dépendances, lance les tests et crée dist\PasswordLab.exe. Si une étape échoue, lis la fin de la fenêtre de commandes.

Depuis VS Code, tu peux aussi exécuter ces commandes dans le dossier extrait.

    py -m pip install -r requirements.txt
    py -m unittest -v
    py interface.py

## Utilisation
1. Génère un exemple fictif avec Ctrl+G, puis clique sur Mon coffre. Utilise ta phrase maître existante. Au premier lancement sans coffre, choisis une phrase unique de 16 caractères minimum et conserve-la séparément.
2. Clique sur Nouvelle fiche, indique le site, le compte facultatif et la catégorie. Coche Favori si souhaité. Enregistrer utilise le dernier tirage. Le programme ne change rien sur le site.
3. Recherche par nom, compte ou catégorie, filtre par catégorie ou par favori. Les favoris sont triés en premier. Les initiales colorées sont générées localement. Chaque catégorie existe tant qu’une fiche la référence.
4. Sélectionne une ligne et clique sur Modifier. Laisse le mot de passe vide pour conserver sa valeur ou entre un nouveau mot de passe. Mettre à jour confirme la modification. Nouvelle fiche annule l’édition. Le bouton étoile change directement le statut favori.
5. Le bouton Copier du coffre concerne la ligne sélectionnée. Celui de l’écran principal concerne le générateur. L’affichage dure 10 secondes. Le nettoyage du presse-papiers après 30 secondes ne traite pas les historiques. Verrouille le coffre après usage. Fermeture automatique après 2 minutes sans clic ni frappe dans la fenêtre.

## Sauvegarde et restauration
Sauvegarder crée un fichier .plab chiffré. Choisis un nouveau nom à chaque export. Conserve une copie séparée du PC. La sauvegarde contient les fiches enregistrées et nécessite la phrase maître de l’export. Aucune récupération sans elle.
Pour restaurer sur un autre PC, crée d’abord un coffre local. Clique sur Restaurer, choisis le .plab et saisis la phrase de l’export. Une confirmation indique les nombres de fiches. La restauration remplace les fiches locales sans fusion. La phrase du coffre local reste active. L’état précédent est sauvegardé dans %LOCALAPPDATA%\PasswordLab\Sauvegardes avant remplacement.
Le fichier actif est %LOCALAPPDATA%\PasswordLab\coffre.db. Les fiches 4.0 sont lues en mémoire, classées Sans catégorie et converties au premier enregistrement. La v4.0 ne lit pas le nouveau format. N’utilise plus l’ancien exécutable après migration.

## Limites
Prototype pour données fictives, sans audit indépendant. AES-256-GCM et Scrypt (N=131072, r=8, p=1). Le contenu ouvert est en mémoire. Aucun effacement garanti de la mémoire, aucune protection contre un poste compromis. Ne publie jamais tes bases ou tes exports. Les tests de logique et les interactions simulées ne remplacent pas un essai graphique sur Windows.
