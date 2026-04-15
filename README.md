# Password Security Analyzer

A local web application that evaluates password strength using a detailed scoring system. Analyzes single passwords in real-time and supports bulk analysis via file upload.

## Quick Start

```bash
pip install -r requirements.txt
python run.py
```

Open **http://localhost:8000** in your browser. API documentation is available at **http://localhost:8000/docs**.

## Features

- **Single password analysis** with real-time feedback as you type
- **Bulk analysis** via .txt file upload (one password per line, max 10,000)
- **Detailed scoring** (0-100) with breakdown of positive factors and penalties
- **Actionable suggestions** for improving password strength
- **CSV export** for bulk analysis results
- **Dark mode** with persistent preference
- **Show/hide password** toggle for both single and bulk views

## Privacy & Security

- All passwords are processed **in-memory only**
- No passwords are stored, logged, or transmitted to external services
- The application runs entirely on your local machine
- No database or persistent storage is used

## Scoring System

### Positive Factors (up to ~100 points)

| Factor | Max Points | Description |
|--------|-----------|-------------|
| Length | 40 | Increasing rewards at 8, 12, and 16+ characters |
| Character Diversity | 20 | 4 points each for: lowercase, uppercase, digits, special chars, unicode |
| Entropy | 30 | Shannon entropy calculation (bits of randomness) |
| Uniqueness | 10 | Ratio of unique characters to total length |

### Penalties (subtracted from score)

| Penalty | Points | Trigger |
|---------|--------|---------|
| Common password | -40 to -25 | Exact/case-insensitive match or substring in top 10k list |
| Leet speak common | -30 | Common password disguised with substitutions |
| Keyboard sequences | -15 | Patterns like "qwerty", "asdf", "1234" |
| Repeated characters | -5 to -15 | 3+ identical characters in a row |
| Sequential characters | -10 to -20 | 3+ ascending/descending characters |
| Leet speak usage | -10 | Predictable character substitutions |
| Dictionary-like | -10 | Contains word-like patterns |

### Classification

| Score Range | Strength |
|-------------|----------|
| 0 - 39 | Weak |
| 40 - 69 | Medium |
| 70 - 100 | Strong |

## Project Structure

```
informationssicherheit/
├── backend/
│   ├── main.py              # FastAPI app setup
│   ├── api.py               # API endpoints
│   ├── models.py            # Request/response models
│   ├── scoring.py           # Core scoring algorithm
│   ├── patterns.py          # Pattern detection
│   ├── common_passwords.py  # Top 10k common passwords
│   └── suggestions.py       # Suggestion generator
├── frontend/
│   ├── index.html           # Single page interface
│   ├── style.css            # Styles + dark mode
│   └── app.js               # Client logic
├── requirements.txt
├── run.py                   # Application launcher
└── README.md
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/analyze` | Analyze a single password (JSON body) |
| POST | `/api/analyze-bulk` | Analyze passwords from uploaded .txt file |
| GET | `/api/health` | Health check |

## Design Decisions

1. **No external password dictionaries at runtime**: The common passwords list is embedded directly in Python to avoid file I/O and external dependencies.
2. **Shannon entropy**: Used as a statistical measure of character randomness, complementing the simpler length/diversity checks.
3. **Heuristic dictionary detection**: Instead of shipping a full dictionary, a simple heuristic detects word-like patterns. This avoids false positives while catching obvious cases.
4. **Leet speak detection**: Reverse-maps common substitutions to catch passwords that look complex but are really common words in disguise.
5. **Client-side debouncing**: 250ms debounce on keystroke analysis prevents excessive API calls while maintaining responsive feel.

## Limitations

- The common password list covers the top 10,000 passwords. Passwords ranked lower may not be detected.
- Dictionary detection uses heuristics, not a real dictionary. Some word-based passwords may not be penalized.
- The entropy calculation measures character distribution within the password, not the entropy of the generation method.
- The tool is designed for educational purposes and local use. It should not replace a dedicated password manager or security audit tool.
- No rate limiting is implemented (not needed for local use).

## Requirements

- Python 3.10+
- Dependencies: FastAPI, Uvicorn, python-multipart
