# Session 03 — Interface Python/C++ avec pybind11

- **Date** : 2026-11-30
- **Contexte** : nouvelle session (nouveau composant : l'interface C++/Python).
  Le contexte du projet est repris depuis `agents.md`.
- **Modèle** : deepseek v4.1-flash (cloud)
- **Objectif** : exposer les classes C++ (`Book`, `User`, `Library`, `FileManager`) à
  Python via `bindings.cpp` + une cible CMake produisant un module importable.

## Utilisateur

> Maintenant l'interface pybind11 : `bindings.cpp` doit exposer les classes C++ à Python,
> et CMake doit produire un module importable (`import bibliotheque_cpp`) sans casser la
> cible CLI. Noms d'API en français, cohérents avec l'interface. Attention aux durées de
> vie des pointeurs renvoyés par `Library`.

## Assistant

*Rappel des contraintes* — `Library` stocke des `unique_ptr<Book>` / `unique_ptr<User>` et
ses getters renvoient des pointeurs bruts ou des `vector<Book*>`.

*Écriture de `bindings.cpp`* :

- `Book` : `titre`, `auteur`, `isbn`, `disponible`, `emprunteur` (lecture seule) ;
- `User` : `nom`, `identifiant`, `livres_empruntes`, `nb_livres_empruntes` ;
- `Library` : `ajouter_livre`, `supprimer_livre`, `trouver_livre`, `rechercher_par_titre`,
  `rechercher_par_auteur`, `livres_disponibles`, `tous_les_livres`, `ajouter_utilisateur`,
  `trouver_utilisateur`, `tous_les_utilisateurs`, `emprunter`, `retourner`,
  `total_livres`, `nb_disponibles`, `nb_empruntes` ;
- `FileManager` : `charger`, `sauvegarder`, `sauvegarde`.

*Point de vigilance appliqué* : politique `reference_internal` sur **tous** les retours de
pointeurs. Sans elle, pybind11 prend possession des objets renvoyés (politique `automatic`
sur les pointeurs) → double-free à la destruction côté Python. Avec `reference_internal`,
l'objet Python reste lié à la `Library` qui le possède.

*Modification de `CMakeLists.txt`* :

- sources noyau factorisées (`CORE_SOURCES`) partagées entre les deux cibles ;
- `find_package(Python3 ... Development.Module)` + `find_package(pybind11 CONFIG)` avec
  `python3 -m pybind11 --cmakedir` en indice (fonctionne avec pybind11 fourni par apt) ;
- nouvelle cible `pybind11_add_module(bibliotheque_cpp ...)` — la cible CLI est inchangée.

*Build* (devcontainer) :

```console
-- Found pybind11: /usr/lib/python3/dist-packages/pybind11/include (found version "2.13.6")
-- Configuring done
[ 91%] Built target bibliotheque
[100%] Linking CXX shared module bibliotheque_cpp.cpython-313-x86_64-linux-gnu.so
[100%] Built target bibliotheque_cpp
```

## Décisions

- Noms d'API en français : cohérents avec l'UI et le cours ; le C++ reste inchangé.
- Une seule vérité pour les sources métier : `CORE_SOURCES` partagé entre CLI et module.

## Résultat

- Module `bibliotheque_cpp` compilé (CPython 3.13 / pybind11 2.13.6).
- Vérification fonctionnelle complète effectuée dans la session 05 (tests d'intégration).
