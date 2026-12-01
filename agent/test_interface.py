#!/usr/bin/env python3
"""Tests d'intégration Python <-> C++ via l'interface pybind11.

À lancer dans le devcontainer, après la compilation du module :
    mkdir -p build && cd build && cmake .. && make && cd ..
    python3 test_interface.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AGENT_DIR / "build"))

import bibliotheque_cpp as biblio  # noqa: E402 (dépend du sys.path ci-dessus)

LIVRE_LIBRE = "9782070360024"     # L'Étranger — disponible dans data/books.txt
LIVRE_EMPRUNTE = "9782253096337"  # Les Misérables — emprunté par USR001
UTILISATEUR_LIBRE = "USR015"      # Alexandra Dumont — aucun emprunt


def main() -> int:
    # On travaille sur une copie des fichiers de données (test non destructif).
    travail = Path(tempfile.mkdtemp(prefix="biblio_"))
    shutil.copy(AGENT_DIR / "data" / "books.txt", travail / "books.txt")
    shutil.copy(AGENT_DIR / "data" / "users.txt", travail / "users.txt")

    fichiers = biblio.FileManager(str(travail / "books.txt"), str(travail / "users.txt"))
    library = biblio.Library()
    assert fichiers.charger(library), "échec du chargement des données"

    total = library.total_livres
    empruntes_initial = library.nb_empruntes
    assert total > 0
    assert library.nb_disponibles + empruntes_initial == total

    # Recherches (partielles et insensibles à la casse, comme en C++)
    resultats = library.rechercher_par_titre("misérables")
    assert len(resultats) == 1 and resultats[0].auteur == "Victor Hugo", resultats
    assert len(library.rechercher_par_auteur("hugo")) == 5  # les 5 livres de Victor Hugo
    assert library.rechercher_par_titre("introuvable-xyz") == []

    # Emprunter / retourner
    livre = library.trouver_livre(LIVRE_LIBRE)
    assert livre is not None and livre.disponible
    assert not library.trouver_livre(LIVRE_EMPRUNTE).disponible
    assert library.trouver_livre(LIVRE_EMPRUNTE).emprunteur == "USR001"
    assert not library.emprunter(LIVRE_EMPRUNTE, UTILISATEUR_LIBRE)  # déjà emprunté
    assert not library.emprunter(LIVRE_LIBRE, "USR999")              # utilisateur inconnu
    assert library.emprunter(LIVRE_LIBRE, UTILISATEUR_LIBRE)
    assert not library.trouver_livre(LIVRE_LIBRE).disponible
    assert library.nb_empruntes == empruntes_initial + 1
    utilisateur = library.trouver_utilisateur(UTILISATEUR_LIBRE)
    assert utilisateur.nb_livres_empruntes == 1
    assert LIVRE_LIBRE in utilisateur.livres_empruntes
    assert library.retourner(LIVRE_LIBRE)
    assert library.trouver_livre(LIVRE_LIBRE).disponible
    assert utilisateur.nb_livres_empruntes == 0
    assert library.nb_empruntes == empruntes_initial
    assert not library.retourner(LIVRE_LIBRE)  # déjà retourné

    # Ajout + aller-retour complet C++ -> disque -> C++
    library.ajouter_livre(biblio.Book("Livre de test", "Auteur de test", "TEST-0001"))
    assert fichiers.sauvegarder(library)
    relecture = biblio.Library()
    assert fichiers.charger(relecture)
    assert relecture.total_livres == total + 1
    assert relecture.trouver_livre("TEST-0001").titre == "Livre de test"

    print(f"OK — interface Python/C++ validée : {total} livres chargés, "
          f"recherches, emprunts, retours et sauvegarde conformes ✔")
    return 0


if __name__ == "__main__":
    sys.exit(main())
