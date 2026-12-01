// Interface pybind11 entre le code C++ du TP (bibliothèque) et l'application
// Python (customTkinter). Le module compilé s'importe via :
//     import bibliotheque_cpp
//
// Compilation : voir CMakeLists.txt (cible `bibliotheque_cpp`).
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_cpp, m) {
    m.doc() = "Interface pybind11 du système de gestion de bibliothèque (TP3).";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>(),
             py::arg("titre"), py::arg("auteur"), py::arg("isbn"))
        .def_property_readonly("titre", &Book::getTitle)
        .def_property_readonly("auteur", &Book::getAuthor)
        .def_property_readonly("isbn", &Book::getISBN)
        .def_property_readonly("disponible", &Book::getAvailability)
        .def_property_readonly("emprunteur", &Book::getBorrowerId)
        .def("__repr__", [](const Book& livre) {
            return "<Book " + livre.getISBN() + " \"" + livre.getTitle() + "\">";
        });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("nom"), py::arg("identifiant"))
        .def_property_readonly("nom", &User::getName)
        .def_property_readonly("identifiant", &User::getUserId)
        .def_property_readonly("livres_empruntes", &User::getBorrowedBooks)
        .def_property_readonly("nb_livres_empruntes", &User::getNumberOfBorrowedBooks)
        .def("__repr__", [](const User& utilisateur) {
            return "<User " + utilisateur.getUserId() + " \"" + utilisateur.getName() + "\">";
        });

    // Les getters renvoient des pointeurs appartenant à la Library :
    // reference_internal garde l'objet parent vivant tant que Python le référence.
    py::class_<Library>(m, "Library")
        .def(py::init<>())
        // Gestion des livres
        .def("ajouter_livre", &Library::addBook, py::arg("livre"))
        .def("supprimer_livre", &Library::removeBook, py::arg("isbn"))
        .def("trouver_livre", &Library::findBookByISBN, py::arg("isbn"),
             py::return_value_policy::reference_internal)
        .def("rechercher_par_titre", &Library::searchBooksByTitle, py::arg("titre"),
             py::return_value_policy::reference_internal)
        .def("rechercher_par_auteur", &Library::searchBooksByAuthor, py::arg("auteur"),
             py::return_value_policy::reference_internal)
        .def("livres_disponibles", &Library::getAvailableBooks,
             py::return_value_policy::reference_internal)
        .def("tous_les_livres", &Library::getAllBooks,
             py::return_value_policy::reference_internal)
        // Gestion des utilisateurs
        .def("ajouter_utilisateur", &Library::addUser, py::arg("utilisateur"))
        .def("trouver_utilisateur", &Library::findUserById, py::arg("identifiant"),
             py::return_value_policy::reference_internal)
        .def("tous_les_utilisateurs", &Library::getAllUsers,
             py::return_value_policy::reference_internal)
        // Opérations d'emprunt
        .def("emprunter", &Library::checkOutBook, py::arg("isbn"), py::arg("identifiant"))
        .def("retourner", &Library::returnBook, py::arg("isbn"))
        // Statistiques
        .def_property_readonly("total_livres", &Library::getTotalBooks)
        .def_property_readonly("nb_disponibles", &Library::getAvailableBookCount)
        .def_property_readonly("nb_empruntes", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("fichier_livres"), py::arg("fichier_utilisateurs"))
        .def("charger", &FileManager::loadLibraryData, py::arg("library"))
        .def("sauvegarder", &FileManager::saveLibraryData, py::arg("library"))
        .def("sauvegarde", &FileManager::createBackup);
}
