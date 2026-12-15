
# Standard English Scrabble tile values.

LETTER_VALUES = {
    **dict.fromkeys("AEILNORSTU", 1),
    **dict.fromkeys("DG", 2),
    **dict.fromkeys("BCMP", 3),
    **dict.fromkeys("FHVWY", 4),
    "K": 5,
    **dict.fromkeys("JX", 8),
    **dict.fromkeys("QZ", 10),
}


def calculate_score(word: str) -> int:
    """Calculate the standard Scrabble letter score of a word."""

    word = word.upper()

    if not word.isalpha():
        raise ValueError("Word must contain alphabetic characters only.")

    return sum(LETTER_VALUES[letter] for letter in word)
