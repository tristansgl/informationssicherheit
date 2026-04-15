"""Generate actionable improvement suggestions based on score breakdown."""

import re

from .models import ScoreBreakdown


def generate_suggestions(password: str, breakdown: ScoreBreakdown) -> list[str]:
    """Return a list of 0-4 improvement suggestions."""
    suggestions: list[str] = []

    # Length suggestions
    if len(password) < 8:
        suggestions.append("Use at least 8 characters -- longer passwords are significantly harder to crack")
    elif len(password) < 12:
        suggestions.append("Consider using 12+ characters for better security")
    elif len(password) < 16:
        suggestions.append("For maximum security, use 16+ characters or a passphrase of 4+ random words")

    # Diversity suggestions
    missing: list[str] = []
    if not re.search(r"[a-z]", password):
        missing.append("lowercase letters")
    if not re.search(r"[A-Z]", password):
        missing.append("uppercase letters")
    if not re.search(r"[0-9]", password):
        missing.append("digits")
    if not re.search(r"[^a-zA-Z0-9]", password):
        missing.append("special characters (!@#$%^&*)")
    if missing:
        suggestions.append(f"Add {', '.join(missing)} to increase character diversity")

    # Common password
    if breakdown.penalties.common_password < 0:
        suggestions.append("Choose a unique password -- this one is too common and easily guessed")

    # Pattern-specific suggestions
    if breakdown.penalties.patterns < 0:
        for detail in breakdown.penalties.details:
            if "keyboard sequence" in detail:
                suggestions.append("Avoid keyboard patterns like 'qwerty' or '1234'")
                break
            if "repeated" in detail:
                suggestions.append("Avoid repeating the same character multiple times in a row")
                break
            if "sequential" in detail:
                suggestions.append("Avoid sequential characters like 'abc' or '321'")
                break
            if "leet speak" in detail.lower() or "substitution" in detail:
                suggestions.append("Simple character substitutions (@ for a, 3 for e) are well-known to attackers")
                break

    # Dictionary-like
    if breakdown.penalties.dictionary_like < 0:
        suggestions.append("Avoid using recognizable words -- try a random passphrase instead")

    # Positive reinforcement
    if not suggestions:
        suggestions.append("Strong password! No major weaknesses detected")

    return suggestions[:4]
