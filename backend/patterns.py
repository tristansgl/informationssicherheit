"""Pattern detection helpers for password analysis."""

import re


# Keyboard rows and common sequences (lowercase)
KEYBOARD_SEQUENCES = [
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "1234567890",
    "0987654321",
    "poiuytrewq",
    "lkjhgfdsa",
    "mnbvcxz",
]

# Leet speak substitution map (leet -> original)
LEET_MAP: dict[str, str] = {
    "@": "a",
    "4": "a",
    "8": "b",
    "(": "c",
    "3": "e",
    "6": "g",
    "#": "h",
    "!": "i",
    "1": "i",
    "|": "l",
    "0": "o",
    "$": "s",
    "5": "s",
    "+": "t",
    "7": "t",
}


def find_keyboard_sequences(password: str, min_length: int = 4) -> list[str]:
    """Find substrings that match keyboard row sequences."""
    lower = password.lower()
    found: list[str] = []
    for seq in KEYBOARD_SEQUENCES:
        for start in range(len(seq) - min_length + 1):
            chunk = seq[start:start + min_length]
            if chunk in lower:
                found.append(chunk)
    # Deduplicate
    return list(dict.fromkeys(found))


def find_repeated_chars(password: str) -> list[str]:
    """Find runs of 3+ identical characters."""
    return re.findall(r"(.)\1{2,}", password)


def find_sequential_chars(password: str, min_length: int = 3) -> list[str]:
    """Find runs of 3+ ascending or descending character ordinals."""
    if len(password) < min_length:
        return []

    sequences: list[str] = []
    asc_start = 0
    desc_start = 0

    for i in range(1, len(password)):
        diff = ord(password[i]) - ord(password[i - 1])

        # Check ascending
        if diff == 1:
            if i - asc_start >= min_length - 1:
                seq = password[asc_start:i + 1]
                if seq not in sequences:
                    sequences.append(seq)
        else:
            asc_start = i

        # Check descending
        if diff == -1:
            if i - desc_start >= min_length - 1:
                seq = password[desc_start:i + 1]
                if seq not in sequences:
                    sequences.append(seq)
        else:
            desc_start = i

    return sequences


def decode_leet_speak(password: str) -> str:
    """Reverse leet speak substitutions to recover likely original word."""
    result = []
    for ch in password:
        result.append(LEET_MAP.get(ch, ch.lower()))
    return "".join(result)


def has_leet_speak(password: str) -> bool:
    """Check if the password uses common leet speak substitutions."""
    leet_chars_used = sum(1 for ch in password if ch in LEET_MAP)
    # Consider it leet speak if at least 2 substitutions are present
    # and they make up a meaningful portion
    return leet_chars_used >= 2 and leet_chars_used / len(password) >= 0.1
