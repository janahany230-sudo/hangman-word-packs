"""scoring.py - Hangman scoring and leaderboard (Role 8).

Public API:
    calculate_score(tries_left, difficulty, hint_used=False) -> int
    save_score(name, score, pack, difficulty) -> bool   (True if made top 10)
    load_scores() -> list[dict]
    show_leaderboard() -> None
"""

import json
from datetime import date
from pathlib import Path

SCORES_FILE = Path(__file__).parent / "scores.json"
MAX_ENTRIES = 10

# Keys must match the level names used in levels.py (agree with Role 7).
DIFFICULTY_MULTIPLIER = {"easy": 1, "medium": 2, "hard": 3}
POINTS_PER_TRY = 10
HINT_PENALTY = 5


def calculate_score(tries_left, difficulty, hint_used=False):
    """Score = tries_left * difficulty multiplier * 10, minus hint penalty.

    Call this only when the player WON. For a loss, the score is 0.
    """
    multiplier = DIFFICULTY_MULTIPLIER.get(str(difficulty).lower(), 1)
    score = max(tries_left, 0) * multiplier * POINTS_PER_TRY
    if hint_used:
        score -= HINT_PENALTY
    return max(score, 0)


def load_scores():
    """Return the saved scores list. Missing/empty/corrupt file -> []."""
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return [e for e in data if isinstance(e, dict) and "score" in e]


def _write_scores(scores):
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, ensure_ascii=False, indent=2)


def save_score(name, score, pack, difficulty):
    """Add a result, keep only the best 10. Returns True if it made the board."""
    if score <= 0:
        return False

    entry = {
        "name": (name or "Player").strip()[:15] or "Player",
        "score": int(score),
        "pack": pack,
        "difficulty": difficulty,
        "date": date.today().isoformat(),
    }
    scores = load_scores()
    scores.append(entry)
    scores.sort(key=lambda e: e["score"], reverse=True)
    scores = scores[:MAX_ENTRIES]

    try:
        _write_scores(scores)
    except OSError:
        print("Warning: could not save the leaderboard file.")
        return False
    return entry in scores


def show_leaderboard():
    """Print the top 10 table."""
    scores = load_scores()
    print("\n=== LEADERBOARD (Top 10) ===")
    if not scores:
        print("No scores yet. Be the first!")
        return

    print(f"{'#':<3} {'Name':<15} {'Score':>6}  {'Pack':<12} {'Level':<8} Date")
    print("-" * 62)
    for i, e in enumerate(scores, start=1):
        print(
            f"{i:<3} {e.get('name', '?'):<15} {e['score']:>6}  "
            f"{str(e.get('pack', '-')):<12} {str(e.get('difficulty', '-')):<8} "
            f"{e.get('date', '-')}"
        )


if __name__ == "__main__":
    # Quick manual check: python scoring.py
    print(calculate_score(5, "hard"))          # 150
    print(calculate_score(5, "hard", True))    # 145
    show_leaderboard()
