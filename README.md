# Scrabble Solver

A Python desktop application that identifies valid Scrabble words from a collection of available English letters using the SOWPODS dictionary.

## Features

- Find valid words using an available collection of letters.
- Calculate standard English Scrabble letter scores.
- Sort results by word length or Scrabble score.
- Save and manage favourite words between sessions.
- Optionally prioritize favourite words in search results.
- Desktop graphical interface built with PySide6.

## Technologies

- Python 3.15+
- PySide6
- pytest
- SOWPODS word list

## Installation

1. Clone the repository.
2. Create a Python virtual environment:

   ```powershell
   py -m venv .venv
   ```

3. Activate the environment:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install PySide6 pytest
   ```

5. Run the application:

   ```powershell
   python -m src.main
   ```

## Testing

Run the automated tests using:

```powershell
python -m pytest
```

## Project Status

Currently under development