#!/usr/bin/env python3
"""Interface graphique (customTkinter) du système de gestion de bibliothèque.

La logique métier provient du code C++ du TP, exposée à Python par l'interface
pybind11 ``bibliotheque_cpp`` (voir ``bindings.cpp``).

Utilisation (dans le devcontainer) :
    mkdir -p build && cd build && cmake .. && make && cd ..
    python3 gui/main.py
"""

import sys
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk

AGENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = AGENT_DIR / "data"
sys.path.insert(0, str(AGENT_DIR / "build"))  # emplacement du module compilé

try:
    import bibliotheque_cpp as biblio
except ImportError as exc:  # module compilé introuvable
    biblio, _ERREUR_IMPORT = None, exc
else:
    _ERREUR_IMPORT = None


def _etat_livre(livre) -> str:
    return "disponible" if livre.disponible else f"emprunté par {livre.emprunteur}"


def _etiquette_livre(livre) -> str:
    return f"{livre.titre} — {livre.auteur} ({livre.isbn}) • {_etat_livre(livre)}"


def _etiquette_utilisateur(utilisateur) -> str:
    livres = ", ".join(utilisateur.livres_empruntes) or "—"
    return (f"{utilisateur.nom} ({utilisateur.identifiant}) • "
            f"{utilisateur.nb_livres_empruntes} emprunt(s) : {livres}")


class ApplicationBibliotheque(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Système de gestion de bibliothèque personnelle — TP3")
        self.geometry("1000x680")
        self.minsize(840, 560)

        self.library = biblio.Library()
        self.fichiers = biblio.FileManager(
            str(DATA_DIR / "books.txt"), str(DATA_DIR / "users.txt"))
        self.fichiers.charger(self.library)

        self._construire_interface()
        self.rafraichir()

    # ------------------------------------------------------------- interface
    def _construire_interface(self) -> None:
        entete = ctk.CTkFrame(self)
        entete.pack(fill="x", padx=12, pady=(12, 0))
        ctk.CTkLabel(entete, text="📚 Gestion de bibliothèque personnelle",
                     font=ctk.CTkFont(size=19, weight="bold")).pack(
            side="left", padx=14, pady=10)
        self.label_stats = ctk.CTkLabel(entete, text="")
        self.label_stats.pack(side="right", padx=14)

        onglets = ctk.CTkTabview(self)
        onglets.pack(fill="both", expand=True, padx=12, pady=12)
        self._construire_onglet_livres(onglets.add("Livres"))
        self._construire_onglet_utilisateurs(onglets.add("Utilisateurs"))
        self._construire_onglet_emprunts(onglets.add("Emprunt / Retour"))

        pied = ctk.CTkFrame(self, fg_color="transparent")
        pied.pack(fill="x", padx=12, pady=(0, 12))
        self.label_statut = ctk.CTkLabel(pied, text="Prêt.")
        self.label_statut.pack(side="left", padx=6)
        ctk.CTkButton(pied, text="💾 Sauvegarder",
                      command=self.action_sauvegarder).pack(side="right", padx=6)

        self.protocol("WM_DELETE_WINDOW", self.action_quitter)

    def _construire_onglet_livres(self, onglet) -> None:
        barre = ctk.CTkFrame(onglet, fg_color="transparent")
        barre.pack(fill="x", pady=(6, 4))
        self.champ_recherche = ctk.CTkEntry(
            barre, placeholder_text="Terme à rechercher…")
        self.champ_recherche.pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(barre, text="Rechercher (titre)", width=140,
                      command=lambda: self.action_rechercher("titre")).pack(side="left", padx=3)
        ctk.CTkButton(barre, text="Rechercher (auteur)", width=150,
                      command=lambda: self.action_rechercher("auteur")).pack(side="left", padx=3)
        ctk.CTkButton(barre, text="Tous", width=60,
                      command=self.rafraichir).pack(side="left", padx=3)
        ctk.CTkButton(barre, text="Disponibles", width=100,
                      command=self.action_afficher_disponibles).pack(side="left", padx=3)

        self.liste_livres = ctk.CTkScrollableFrame(onglet, label_text="Livres")
        self.liste_livres.pack(fill="both", expand=True, pady=4)

        ajout = ctk.CTkFrame(onglet, fg_color="transparent")
        ajout.pack(fill="x", pady=(4, 6))
        self.champ_titre = ctk.CTkEntry(ajout, placeholder_text="Titre")
        self.champ_titre.grid(row=0, column=0, padx=(0, 6), sticky="ew")
        self.champ_auteur = ctk.CTkEntry(ajout, placeholder_text="Auteur")
        self.champ_auteur.grid(row=0, column=1, padx=6, sticky="ew")
        self.champ_isbn = ctk.CTkEntry(ajout, placeholder_text="ISBN")
        self.champ_isbn.grid(row=0, column=2, padx=6, sticky="ew")
        ctk.CTkButton(ajout, text="Ajouter le livre", width=130,
                      command=self.action_ajouter_livre).grid(row=0, column=3, padx=(6, 0))
        self.champ_isbn_suppr = ctk.CTkEntry(ajout, placeholder_text="ISBN à supprimer")
        self.champ_isbn_suppr.grid(row=1, column=0, columnspan=2, pady=(6, 0), sticky="ew")
        ctk.CTkButton(ajout, text="Supprimer le livre", width=140,
                      command=self.action_supprimer_livre).grid(
            row=1, column=3, padx=(6, 0), pady=(6, 0))
        for colonne in range(3):
            ajout.grid_columnconfigure(colonne, weight=1)

    def _construire_onglet_utilisateurs(self, onglet) -> None:
        self.liste_utilisateurs = ctk.CTkScrollableFrame(onglet, label_text="Utilisateurs")
        self.liste_utilisateurs.pack(fill="both", expand=True, pady=(6, 4))

        ajout = ctk.CTkFrame(onglet, fg_color="transparent")
        ajout.pack(fill="x", pady=(4, 6))
        self.champ_nom_utilisateur = ctk.CTkEntry(ajout, placeholder_text="Nom")
        self.champ_nom_utilisateur.grid(row=0, column=0, padx=(0, 6), sticky="ew")
        self.champ_id_utilisateur = ctk.CTkEntry(ajout, placeholder_text="Identifiant")
        self.champ_id_utilisateur.grid(row=0, column=1, padx=6, sticky="ew")
        ctk.CTkButton(ajout, text="Ajouter l'utilisateur", width=160,
                      command=self.action_ajouter_utilisateur).grid(row=0, column=2)
        ajout.grid_columnconfigure(0, weight=1)
        ajout.grid_columnconfigure(1, weight=1)

    def _construire_onglet_emprunts(self, onglet) -> None:
        cadre = ctk.CTkFrame(onglet, fg_color="transparent")
        cadre.pack(fill="x", pady=(12, 4))
        ctk.CTkLabel(cadre, text="Livre :").grid(row=0, column=0, padx=(0, 6))
        self.var_livre = ctk.StringVar(value="—")
        self.menu_livre = ctk.CTkOptionMenu(cadre, variable=self.var_livre, values=["—"])
        self.menu_livre.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        ctk.CTkLabel(cadre, text="Utilisateur :").grid(row=0, column=2, padx=(0, 6))
        self.var_utilisateur = ctk.StringVar(value="—")
        self.menu_utilisateur = ctk.CTkOptionMenu(
            cadre, variable=self.var_utilisateur, values=["—"])
        self.menu_utilisateur.grid(row=0, column=3, sticky="ew")
        cadre.grid_columnconfigure(1, weight=1)
        cadre.grid_columnconfigure(3, weight=1)

        actions = ctk.CTkFrame(onglet, fg_color="transparent")
        actions.pack(fill="x", pady=8)
        ctk.CTkButton(actions, text="📖 Emprunter", width=140,
                      command=self.action_emprunter).pack(side="left", padx=(0, 8))
        ctk.CTkButton(actions, text="↩️ Retourner", width=140,
                      command=self.action_retourner).pack(side="left")

        self.label_operation = ctk.CTkLabel(
            onglet, text="Choisissez un livre et un utilisateur, puis une action.",
            justify="left", wraplength=760)
        self.label_operation.pack(anchor="w", pady=8)

    # --------------------------------------------------------------- données
    def rafraichir(self) -> None:
        """Recharge toutes les vues à partir de l'état de la Library C++."""
        for enfant in self.liste_livres.winfo_children():
            enfant.destroy()
        for livre in self.library.tous_les_livres():
            ctk.CTkLabel(self.liste_livres, text=_etiquette_livre(livre),
                         anchor="w", justify="left").pack(fill="x", padx=6, pady=2)

        for enfant in self.liste_utilisateurs.winfo_children():
            enfant.destroy()
        for utilisateur in self.library.tous_les_utilisateurs():
            ctk.CTkLabel(self.liste_utilisateurs, text=_etiquette_utilisateur(utilisateur),
                         anchor="w", justify="left").pack(fill="x", padx=6, pady=2)

        livres = [l for l in self.library.tous_les_livres()]
        self._livres_par_etiquette = {_etiquette_livre(l): l.isbn for l in livres}
        utilisateurs = self.library.tous_les_utilisateurs()
        self._utilisateurs_par_etiquette = {
            _etiquette_utilisateur(u): u.identifiant for u in utilisateurs}
        self.menu_livre.configure(values=list(self._livres_par_etiquette) or ["—"])
        self.menu_utilisateur.configure(
            values=list(self._utilisateurs_par_etiquette) or ["—"])
        self.var_livre.set(next(iter(self._livres_par_etiquette), "—"))
        self.var_utilisateur.set(next(iter(self._utilisateurs_par_etiquette), "—"))

        self.label_stats.configure(
            text=(f"{self.library.total_livres} livres • "
                  f"{self.library.nb_disponibles} disponibles • "
                  f"{self.library.nb_empruntes} empruntés • "
                  f"{len(utilisateurs)} utilisateurs"))

    def _message(self, texte: str) -> None:
        self.label_statut.configure(text=texte)

    # -------------------------------------------------------------- actions
    def action_rechercher(self, champ: str) -> None:
        terme = self.champ_recherche.get().strip()
        if not terme:
            self.rafraichir()
            return
        if champ == "titre":
            resultats = self.library.rechercher_par_titre(terme)
        else:
            resultats = self.library.rechercher_par_auteur(terme)
        for enfant in self.liste_livres.winfo_children():
            enfant.destroy()
        if not resultats:
            ctk.CTkLabel(self.liste_livres, text="Aucun livre trouvé.",
                         anchor="w").pack(fill="x", padx=6, pady=2)
        for livre in resultats:
            ctk.CTkLabel(self.liste_livres, text=_etiquette_livre(livre),
                         anchor="w", justify="left").pack(fill="x", padx=6, pady=2)
        self._message(f"{len(resultats)} résultat(s) pour « {terme} ».")

    def action_afficher_disponibles(self) -> None:
        for enfant in self.liste_livres.winfo_children():
            enfant.destroy()
        livres = self.library.livres_disponibles()
        for livre in livres:
            ctk.CTkLabel(self.liste_livres, text=_etiquette_livre(livre),
                         anchor="w", justify="left").pack(fill="x", padx=6, pady=2)
        self._message(f"{len(livres)} livre(s) disponible(s).")

    def action_ajouter_livre(self) -> None:
        titre = self.champ_titre.get().strip()
        auteur = self.champ_auteur.get().strip()
        isbn = self.champ_isbn.get().strip()
        if not (titre and auteur and isbn):
            self._message("Titre, auteur et ISBN sont requis.")
            return
        if self.library.trouver_livre(isbn) is not None:
            self._message(f"Un livre avec l'ISBN {isbn} existe déjà.")
            return
        self.library.ajouter_livre(biblio.Book(titre, auteur, isbn))
        for champ in (self.champ_titre, self.champ_auteur, self.champ_isbn):
            champ.delete(0, "end")
        self._message(f"Livre « {titre} » ajouté.")
        self.rafraichir()

    def action_supprimer_livre(self) -> None:
        isbn = self.champ_isbn_suppr.get().strip()
        if not isbn:
            self._message("Entrez l'ISBN du livre à supprimer.")
            return
        if self.library.supprimer_livre(isbn):
            self.champ_isbn_suppr.delete(0, "end")
            self._message(f"Livre {isbn} supprimé.")
            self.rafraichir()
        else:
            self._message(f"Aucun livre avec l'ISBN {isbn}.")

    def action_ajouter_utilisateur(self) -> None:
        nom = self.champ_nom_utilisateur.get().strip()
        identifiant = self.champ_id_utilisateur.get().strip()
        if not (nom and identifiant):
            self._message("Nom et identifiant sont requis.")
            return
        if self.library.trouver_utilisateur(identifiant) is not None:
            self._message(f"Un utilisateur avec l'ID {identifiant} existe déjà.")
            return
        self.library.ajouter_utilisateur(biblio.User(nom, identifiant))
        for champ in (self.champ_nom_utilisateur, self.champ_id_utilisateur):
            champ.delete(0, "end")
        self._message(f"Utilisateur « {nom} » ajouté.")
        self.rafraichir()

    def action_emprunter(self) -> None:
        isbn = self._livres_par_etiquette.get(self.var_livre.get())
        identifiant = self._utilisateurs_par_etiquette.get(self.var_utilisateur.get())
        if isbn is None or identifiant is None:
            self._message("Sélectionnez un livre et un utilisateur.")
            return
        if self.library.emprunter(isbn, identifiant):
            livre = self.library.trouver_livre(isbn)
            self._message(f"« {livre.titre} » emprunté par {identifiant}.")
            self.rafraichir()
        else:
            self._message("Emprunt impossible : livre déjà emprunté ou données invalides.")

    def action_retourner(self) -> None:
        isbn = self._livres_par_etiquette.get(self.var_livre.get())
        if isbn is None:
            self._message("Sélectionnez un livre.")
            return
        if self.library.retourner(isbn):
            self._message(f"Livre {isbn} retourné.")
            self.rafraichir()
        else:
            self._message("Retour impossible : ce livre n'est pas emprunté.")

    def action_sauvegarder(self) -> None:
        if self.fichiers.sauvegarder(self.library):
            self._message("Données sauvegardées dans data/.")
        else:
            self._message("Erreur lors de la sauvegarde.")

    def action_quitter(self) -> None:
        self.fichiers.sauvegarder(self.library)
        self.destroy()


def main() -> int:
    if biblio is None:
        racine = ctk.CTk()
        racine.withdraw()
        messagebox.showerror(
            "Module C++ introuvable",
            f"Le module bibliotheque_cpp n'a pas pu être importé :\n{_ERREUR_IMPORT}\n\n"
            "Compilez d'abord l'interface :\n"
            "  mkdir -p build && cd build && cmake .. && make && cd ..\n"
            "puis relancez : python3 gui/main.py")
        return 1
    ApplicationBibliotheque().mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
