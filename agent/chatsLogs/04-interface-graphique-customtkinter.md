# Session 04 — Interface graphique customTkinter

- **Date** : 2026-11-30
- **Contexte** : nouvelle session (nouveau composant : la GUI).
- **Modèle** : deepseek v4.1-flash (cloud)
- **Objectif** : remplacer le menu CLI par une GUI `gui/main.py` qui utilise le module
  `bibliotheque_cpp` (toute la logique reste en C++).

## Utilisateur

> Maintenant la GUI customTkinter (`gui/main.py`) : onglets Livres / Utilisateurs /
> Emprunt–Retour, recherche par titre ou auteur, affichage des livres disponibles,
> ajout/suppression de livres, ajout d'utilisateurs, statistiques et sauvegarde.
> Elle doit charger `data/books.txt` et `data/users.txt` au démarrage.

## Assistant

*Structure retenue* (une seule fenêtre `CTk`, pas de sur-ingénierie) :

- en-tête : titre + statistiques (`n livres • n disponibles • n empruntés • n utilisateurs`) ;
- onglet **Livres** : recherche (titre/auteur, réutilise `rechercher_par_*` du C++),
  boutons Tous / Disponibles, liste défilante, ajout et suppression par ISBN ;
- onglet **Utilisateurs** : liste (nom, ID, emprunts) + ajout ;
- onglet **Emprunt / Retour** : deux menus déroulants (livre, utilisateur) + boutons
  Emprunter / Retourner, avec messages d'état ;
- pied : statut + bouton « Sauvegarder » ; sauvegarde automatique à la fermeture.

*Choix techniques* :

- `sys.path` pointe vers `build/` pour importer le module compilé ; si le module est
  absent, un `messagebox` explique comment le compiler (pas de traceback brut) ;
- les opérations Python ↔ C++ passent **exclusivement** par le module pybind11 :
  aucune logique métier n'est dupliquée en Python ;
- customTkinter ajouté à l'image du devcontainer (`python3-dev`, `python3-pip`,
  `pip3 install customtkinter`).

*Vérifications* :

```console
$ python3 -c "import ast; ast.parse(open('gui/main.py', encoding='utf-8').read())"
syntaxe OK
$ python3 -c "import customtkinter; print(customtkinter.__version__)"
6.0.0
```

## Décisions

- Le rafraîchissement des vues repart toujours de l'état de la `Library` C++
  (source de vérité unique).
- Libellés et messages entièrement en français, comme le reste du projet.

## Résultat

- `gui/main.py` écrit et importable ; test de fumée complet (construction des widgets
  sur les vraies données) en session 05 sous Xvfb : 41 livres et 25 utilisateurs affichés.
