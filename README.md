# Scrabble Solver

A desktop application built with Python and PySide6 that finds valid words from a collection of available letters using the CSW24 (Collins Scrabble Words 2024) dictionary.
The application is designed to help players find possible word combinations in Scrabble and other word-based games, including games that allow larger letter combinations.

## Features

- **Word Finder:** Find all valid dictionary words that can be constructed from a given set of letters.
- **CSW24 Dictionary:** Uses the CSW24 word list, containing approximately 280,887 unique entries.
- **Letter Frequency Validation:** Ensures that words do not use more instances of a letter than are available in the input.
- **Scrabble Scoring:** Calculates standard English Scrabble letter scores for each result.
- **Sorting Options:**
  - Word length (descending), followed by alphabetical order.
  - Scrabble score (descending), followed by word length and alphabetical order.
- **Favourites:** Save and manage favourite words locally.
- **Favourite Prioritization:** Optionally display favourite matching words before other results while preserving the selected sorting order.
- **Persistent Storage:** Favourite words are saved locally in a JSON file and retained between application sessions.
- **Clipboard Support:** Copy selected words using the Copy Selected button, Ctrl+C, or the right-click context menu.
- **Input Validation:** Accepts alphabetic characters only, without imposing a maximum input length.

## Technologies

- Python 3.15+
- PySide6 – Desktop graphical user interface.
- pytest – Automated testing framework.
- pytest-qt – Automated GUI testing.
- JSON – Local storage of favourite words.


## Requirements

- Python 3.15 or later
- CSW24 dictionary file (`CSW24.txt`)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Tom-Yakovlev/Scrabble-Solver.git
cd Scrabble-Solver
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution, temporarily allow activation for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install PySide6 pytest pytest-qt
```

### 5. Add the dictionary

Place your locally obtained `CSW24.txt` dictionary file inside the project's `data/` directory:

```text
Scrabble-Solver/
└── data/
    └── CSW24.txt
```

The dictionary is intentionally excluded from version control and must be supplied separately.

## Running the Application

With the virtual environment activated, run:

```bash
python -m src.main
```

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest
```

To run a particular test file:

```bash
python -m pytest tests/test_solver.py
```

## Dictionary and Storage

### Dictionary

The application uses the CSW24 (Collins Scrabble Words 2024) dictionary.

The dictionary file is stored locally in `data/CSW24.txt` and is excluded from the public Git repository.

### Favourites

Favourite words are stored in a local JSON file:

**Windows:**

```text
%LOCALAPPDATA%\ScrabbleSolver\favorites.json
```

The favourites file is created automatically when the application first saves a favourite. It is not stored in the project directory.

## Current Limitations

- Blank tiles are not currently supported.
- Input is restricted to alphabetic characters.
- Scrabble scores use standard English letter values and do not account for board multipliers, premium squares, or other game-specific scoring rules.
- The application does not currently support game-specific dictionaries or scoring systems.