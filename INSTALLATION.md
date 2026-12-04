# Installing PRIMORA with pip (experimental)

PRIMORA 0.1.0 is an early developer release. The PyPI distribution name is **primora-lang**; the installed terminal command is **pri**.

## Requirements

- Python 3.10 or newer
- pip
- Internet access for installation from the Git repository or package index

## Install from the GitHub repository

Until a release is published to the Python Package Index, install directly from the repository:

~~~bash
python -m pip install --upgrade pip
python -m pip install "git+https://github.com/lx-obsidian-labs/PRIMORA.git"
~~~

If Git is not installed or you prefer a local checkout:

~~~bash
python -m pip install .
~~~

Run the commands from the repository root (the folder containing pyproject.toml).

## Verify the installation

~~~bash
pri --version
pri --help
pri check language/examples/hello.pri
~~~

## Run a program

~~~bash
pri run path/to/your_program.pri
~~~

The run command parses source into canonical AST v1 and executes it with the Python AST runtime. Programs using ask prompt for input in the terminal. The check command parses source but does not execute it.

## Create a program

Create a file named hello.pri:

~~~pri
set name to "PRIMORA"
show "Hello, " + name

repeat 3 times
    show "I am learning to program."
end
~~~

Run it with pri run hello.pri.

## Uninstall

~~~bash
python -m pip uninstall primora-lang
~~~

## Scope and safety

This is a Python-hosted language prototype, not a standalone native compiler or secure sandbox. The package installs no third-party runtime dependencies. It does not provide file, network, shell, database, GUI or external-library APIs to PRIMORA programs. Do not treat the current interpreter as a security boundary for hostile source. The canonical AST runtime is the execution target; the older source interpreter remains in the repository for compatibility and research comparisons.

A PyPI installation is not available until a package release has actually been published. The Git installation above is the supported first installation route.
