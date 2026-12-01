# 🛠️ Agent Project Guide : Bibliothèque C++ & GUI Python

Résumé de l'état du projet, tenu à jour au fil des sessions d'assistance IA
(voir `chatsLogs/`). À relire avant chaque session et à mettre à jour à chaque
commit important.

## 🎯 Objectif du projet

* **Base (TP C++)** : utilitaire compilé `bibliotheque` gérant une bibliothèque
  personnelle à partir de `books.txt` et `users.txt` (`data/`).
* **Partie 3 (LLM agentique)** : remplacer l'interface en ligne de commande par
  une **interface graphique Python (customTkinter)** branchée sur la logique
  C++ existante via une interface **pybind11**.

## 🏗️ Technologies

* **C++17** — logique métier (`library.cpp`, `book.cpp`, `user.cpp`, `filemanager.cpp`)
* **pybind11** — `bindings.cpp` expose `Book`, `User`, `Library`, `FileManager` à Python
* **Python 3 + customTkinter** — interface graphique (`gui/main.py`)
* **CMake** — construit les deux cibles
* **Dev container VS Code** — `.devcontainer/` (outils C++, Python, customTkinter)

## ⚙️ Compilation

```bash
mkdir -p build && cd build
cmake ..
make
```

Deux cibles :
* `bibliotheque` — application en ligne de commande ;
* `bibliotheque_cpp` — module Python importable produit dans `build/`.

## 🐍 Python (Partie 3)

```bash
python3 test_interface.py   # tests d'intégration Python <-> C++ (asserts)
python3 gui/main.py         # interface graphique
```

La GUI charge `data/books.txt` et `data/users.txt` au démarrage (via
`FileManager`), se sauvegarde avec le bouton « Sauvegarder » et
automatiquement à la fermeture.

## 📂 Données et usage (CLI)

L'application dépend des fichiers `data/books.txt` et `data/users.txt` fournis
dans le projet. Pour tester le code :

```bash
./bibliotheque -d <chemin_vers_agent/data>
```

## 🤖 Collaboration avec l'IA (Partie 3)

* Les sessions de chat sont exportées dans `chatsLogs/*.md` et commitées.
* Une session par composant ; nouvelle session (ou /compact) dès que le sujet
  change pour maîtriser le contexte et les tokens.
* `agents.md` sert de mémoire inter-session : il évolue à chaque étape.

## 🔍 Structure du code

* `bindings.cpp` — interface C++/Python (pybind11)
* `gui/main.py` — interface graphique customTkinter
* `test_interface.py` — tests d'intégration Python <-> C++
* `main.cpp` — point d'entrée de l'application en ligne de commande
* `library.{h,cpp}`, `book.{h,cpp}`, `user.{h,cpp}`, `filemanager.{h,cpp}` — logique métier
* `data/` — fichiers d'entrée (`books.txt`, `users.txt`)

## 📌 État du projet

* CLI C++ : fonctionnelle (logique des TP précédents).
* Module pybind11 + GUI customTkinter : terminés (Partie 3), tests d'intégration OK.
* Correctif devcontainer : `reinstall-cmake.sh` converti en LF + `.gitattributes`.
* `FileManager` tolérant aux fichiers de données CRLF (édition sous Windows).
* Remise Partie 3 effectuée (commit `[REMISE] Partie 3`).
