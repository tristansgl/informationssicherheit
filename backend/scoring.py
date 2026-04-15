"""Core password scoring algorithm."""

import math
import re
import string

from .common_passwords import COMMON_PASSWORDS
from .models import AnalysisResult, PenaltyBreakdown, ScoreBreakdown
from .patterns import (
    decode_leet_speak,
    find_keyboard_sequences,
    find_repeated_chars,
    find_sequential_chars,
    has_leet_speak,
)
from .suggestions import generate_suggestions


def analyze_password(password: str) -> AnalysisResult:
    """Analyze a password and return a full scoring result."""
    length_score = _score_length(password)
    diversity_score = _score_diversity(password)
    entropy_score = _score_entropy(password)
    uniqueness_score = _score_uniqueness(password)

    common_penalty, common_details = _penalty_common(password)
    pattern_penalty, pattern_details = _penalty_patterns(password)
    dict_penalty, dict_details = _penalty_dictionary_like(password)

    all_details = common_details + pattern_details + dict_details
    total_penalty = common_penalty + pattern_penalty + dict_penalty

    penalties = PenaltyBreakdown(
        common_password=common_penalty,
        patterns=pattern_penalty,
        dictionary_like=dict_penalty,
        details=all_details,
    )

    breakdown = ScoreBreakdown(
        length=length_score,
        diversity=diversity_score,
        entropy=round(entropy_score, 1),
        uniqueness=uniqueness_score,
        penalties=penalties,
    )

    raw = length_score + diversity_score + entropy_score + uniqueness_score + total_penalty
    score = max(0, min(100, round(raw)))
    label = _classify(score)
    suggestions = generate_suggestions(password, breakdown)

    return AnalysisResult(
        score=score,
        label=label,
        breakdown=breakdown,
        suggestions=suggestions,
    )


def _score_length(password: str) -> int:
    """Score based on password length."""
    n = len(password)
    if n <= 4:
        return 5
    elif n <= 7:
        return 15
    elif n <= 11:
        return 25
    elif n <= 15:
        return 35
    else:
        return 40


def _score_diversity(password: str) -> int:
    """Score based on character class diversity (4 pts each, max 20)."""
    score = 0
    if re.search(r"[a-z]", password):
        score += 4
    if re.search(r"[A-Z]", password):
        score += 4
    if re.search(r"[0-9]", password):
        score += 4
    if re.search(r"[^a-zA-Z0-9]", password):
        score += 4
    # Bonus for unicode/extended characters beyond printable ASCII
    if any(ord(ch) > 126 for ch in password):
        score += 4
    return score


def _score_entropy(password: str) -> float:
    """Score based on Shannon entropy of the password."""
    if not password:
        return 0.0
    freq: dict[str, int] = {}
    for ch in password:
        freq[ch] = freq.get(ch, 0) + 1
    length = len(password)
    entropy_per_char = -sum(
        (count / length) * math.log2(count / length)
        for count in freq.values()
    )
    total_bits = entropy_per_char * length
    return min(30.0, total_bits * 0.5)


def _score_uniqueness(password: str) -> int:
    """Score based on ratio of unique characters."""
    if not password:
        return 0
    ratio = len(set(password)) / len(password)
    return round(ratio * 10)


def _penalty_common(password: str) -> tuple[int, list[str]]:
    """Penalty for matching common passwords."""
    details: list[str] = []

    # Exact match
    if password in COMMON_PASSWORDS:
        details.append("This is one of the most commonly used passwords")
        return -40, details

    # Case-insensitive match
    if password.lower() in COMMON_PASSWORDS:
        details.append("This is a common password (case-insensitive match)")
        return -35, details

    # Substring match: check if password contains a common password of length >= 6
    lower = password.lower()
    for common in COMMON_PASSWORDS:
        if len(common) >= 6 and common in lower:
            details.append(f"Contains common password '{common}' as a substring")
            return -25, details

    # Check leet-decoded version
    if has_leet_speak(password):
        decoded = decode_leet_speak(password)
        if decoded in COMMON_PASSWORDS:
            details.append("This is a common password disguised with character substitutions")
            return -30, details

    return 0, details


def _penalty_patterns(password: str) -> tuple[int, list[str]]:
    """Penalty for detectable patterns."""
    penalty = 0
    details: list[str] = []

    # Keyboard sequences
    kb_seqs = find_keyboard_sequences(password)
    if kb_seqs:
        penalty -= 15
        details.append(f"Contains keyboard sequence pattern ('{kb_seqs[0]}')")

    # Repeated characters
    repeats = find_repeated_chars(password)
    if repeats:
        repeat_penalty = min(15, len(repeats) * 5)
        penalty -= repeat_penalty
        details.append(f"Contains {len(repeats)} repeated character pattern(s)")

    # Sequential characters
    seqs = find_sequential_chars(password)
    if seqs:
        seq_penalty = min(20, len(seqs) * 10)
        penalty -= seq_penalty
        details.append(f"Contains sequential character pattern(s) ('{seqs[0]}')")

    # Leet speak
    if has_leet_speak(password):
        penalty -= 10
        details.append("Uses predictable character substitutions (leet speak)")

    return penalty, details


def _penalty_dictionary_like(password: str) -> tuple[int, list[str]]:
    """Penalty for dictionary-like substrings."""
    # Strip digits and special chars, check for long lowercase runs
    stripped = re.sub(r"[^a-zA-Z]", "", password).lower()
    if len(stripped) >= 5:
        # Check for a run of 5+ lowercase letters (heuristic for "looks like a word")
        if re.search(r"[a-z]{5,}", stripped):
            return -10, ["Contains a dictionary-like word pattern"]
    return 0, []


def _classify(score: int) -> str:
    """Classify score into strength label."""
    if score <= 39:
        return "weak"
    elif score <= 69:
        return "medium"
    else:
        return "strong"
