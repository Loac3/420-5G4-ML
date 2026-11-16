# 🛠️ Agent Project Guide: C++ Library

This file details the structure, build process, and usage of the C++ component located in the `agent/` directory.

## 🎯 Project Goal

The primary purpose of this project is to provide a robust, compiled utility (named `bibliotheque`) capable of interacting with specific data files (`books.txt`, `users.txt`) provided within the project's data directory.

## 🏗️ Technology Stack

*   **Language:** C++
*   **Build System:** CMake
*   **Environment:** Designed to run within a VSCode Dev Container configured for C++.

## ⚙️ Build and Compilation

The project must be compiled before use. The standard procedure using CMake is as follows:

1.  Navigate to the project root and create a build directory:
    ```bash
    $ mkdir build
    ```
2.  Change into the build directory:
    ```bash
    $ cd build
    ```
3.  Configure the build using CMake:
    ```bash
    $ cmake ..
    ```
4.  Compile the project:
    ```bash
    $ make
    ```

## 📂 Data and Usage

The application relies on data located in the `agent/data/` subdirectory. This data includes `books.txt` and `users.txt`.

To test the code, you must invoke the compiled executable (`bibliotheque`) and explicitly provide the path to this data directory:

```bash
./bibliotheque -d <path_to_agent/data>
```

## 🔍 Code Structure (Inferred)

Based on related files, the project structure suggests key components for handling library logic and main execution:
*   `agent/main.cpp`: Entry point of the application.
*   `agent/library.cpp`: Core business logic for the library functions.
*   `agent/filemanager.cpp`: Logic related to file I/O and data handling.
*   `agent/data/`: Contains input files (`books.txt`, `users.txt`).