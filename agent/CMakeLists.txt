cmake_minimum_required(VERSION 3.21)
project(bibliotheque)

# Specifie qu'on veut la version C++17 du langage
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

# Coeur de la bibliotheque, partage entre l'application et le module Python
set(CORE_SOURCES book.cpp filemanager.cpp library.cpp user.cpp)

# Application en ligne de commande
add_executable(${PROJECT_NAME} main.cpp ${CORE_SOURCES})
target_compile_options(${PROJECT_NAME} PRIVATE -Wall -Wextra -Wpedantic)

# Interface Python (pybind11) : produit le module importable `bibliotheque_cpp`
find_package(Python3 COMPONENTS Interpreter Development.Module REQUIRED)

# pybind11 est fourni par le devcontainer (apt) ou peut-être par pip
execute_process(
    COMMAND ${Python3_EXECUTABLE} -m pybind11 --cmakedir
    OUTPUT_VARIABLE PYBIND11_CMAKEDIR
    OUTPUT_STRIP_TRAILING_WHITESPACE
    ERROR_QUIET)
find_package(pybind11 CONFIG REQUIRED HINTS ${PYBIND11_CMAKEDIR})

pybind11_add_module(bibliotheque_cpp bindings.cpp ${CORE_SOURCES})
target_compile_options(bibliotheque_cpp PRIVATE -Wall -Wextra -Wpedantic)
