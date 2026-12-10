# levels.py
"""levels.py - Difficulty levels and hints for the Hangman game.

Responsibilities (Role 7):
  * Difficulty levels: easy (8 tries), medium (6), hard (4)
  * Filtering words by length according to the level
  * One hint per game, which costs points

How other modules use this file:
  * loader.py : filter_words(words, level) inside get_random_word(pack, level)
  * game.py   : Game(word, get_max_tries(level))
  * ui.py     : list_levels() / get_level(key) for the level menu
  * scoring.py: get_multiplier(level) and HintManager.penalty
"""

from dataclasses import dataclass

# ----------------------------------------------------------------------
# Levels
# ----------------------------------------------------------------------


@dataclass(frozen=True)
class Level:
    key: str          # internal id: "easy" / "medium" / "hard"
    label: str        # name shown to the player
    max_tries: int    # wrong guesses allowed
    min_len: int      # shortest word allowed
    max_len: int      # longest word allowed (None = no limit)
    multiplier: int   # score multiplier used by scoring.py


LEVELS = {
    "easy": Level("easy", "Easy", max_tries=8, min_len=3, max_len=6, multiplier=1),
    "medium": Level("medium", "Medium", max_tries=6, min_len=5, max_len=8, multiplier=2),
    "hard": Level("hard", "Hard", max_tries=4, min_len=7, max_len=None, multiplier=3),
}

DEFAULT_LEVEL = "medium"


def get_level(key=DEFAULT_LEVEL):
    """Return the Level object for a key (case-insensitive).

    Raises ValueError if the level does not exist.
    """
    k = str(key).strip().lower()
    if k not in LEVELS:
        raise ValueError(
            f"Unknown level '{key}'. Available: {', '.join(LEVELS)}"
        )
    return LEVELS[k]


def list_levels():
    """Return all levels in order (easy -> hard), handy for the menu."""
    return list(LEVELS.values())


def get_max_tries(key=DEFAULT_LEVEL):
    """Number of wrong guesses allowed at this level."""
    return get_level(key).max_tries


def get_multiplier(key=DEFAULT_LEVEL):
    """Difficulty multiplier for the score formula."""
    return get_level(key).multiplier


# ----------------------------------------------------------------------
# Filtering words by length
# ----------------------------------------------------------------------


def _word_text(entry):
    """Words may be plain strings or dicts like {"word": ..., "hint": ...}."""
    if isinstance(entry, dict):
        return str(entry.get("word", ""))
    return str(entry)


def is_valid_length(word, key=DEFAULT_LEVEL):
    """True if the word's length fits the level."""
    level = get_level(key)
    n = len(word.strip())
    if n < level.min_len:
        return False
    return level.max_len is None or n <= level.max_len


def filter_words(words, key=DEFAULT_LEVEL):
    """Keep only the words that fit the level's length range.

    If nothing matches (e.g. a small pack), the original list is returned
    so the game can still start instead of crashing.
    """
    filtered = [w for w in words if is_valid_length(_word_text(w), key)]
    return filtered if filtered else list(words)


# ----------------------------------------------------------------------
# Hints
# ----------------------------------------------------------------------

HINT_PENALTY = 10   # points deducted when the hint is used
MAX_HINTS = 1       # one hint per game


class HintManager:
    """Tracks the single hint a player may use in one game.

    Usage:
        hints = HintManager("Has a long trunk")
        if hints.can_use():
            text = hints.use()
        score -= hints.penalty        # penalty is 0 if no hint was used
    """

    def __init__(self, hint_text, max_hints=MAX_HINTS, penalty=HINT_PENALTY):
        self.hint_text = (hint_text or "").strip()
        self.max_hints = max_hints
        self.penalty_per_hint = penalty
        self.used = 0

    def can_use(self):
        """True if a hint exists and the player still has one left."""
        return bool(self.hint_text) and self.used < self.max_hints

    def use(self):
        """Consume the hint and return its text (None if not available)."""
        if not self.can_use():
            return None
        self.used += 1
        return self.hint_text

    @property
    def hints_left(self):
        return max(0, self.max_hints - self.used) if self.hint_text else 0

    @property
    def penalty(self):
        """Total points to deduct for hints used so far."""
        return self.used * self.penalty_per_hint


def get_hint(entry):
    """Extract the hint from a word entry ({"word":..., "hint":...}).

    Returns an empty string if the entry has no hint.
    """
    if isinstance(entry, dict):
        return str(entry.get("hint", "")).strip()
    return ""


# ----------------------------------------------------------------------
# Quick self-test:  python levels.py
# ----------------------------------------------------------------------

if __name__ == "__main__":
    for lv in list_levels():
        rng = f"{lv.min_len}-{lv.max_len or '+'}"
        print(f"{lv.label:<7} tries={lv.max_tries} length={rng} x{lv.multiplier}")

    sample = [
        {"word": "cat", "hint": "Says meow"},
        {"word": "elephant", "hint": "Has a trunk"},
        {"word": "giraffe", "hint": "Very tall"},
        {"word": "tiger", "hint": "Striped big cat"},
    ]
    for key in ("easy", "medium", "hard"):
        print(key, [w["word"] for w in filter_words(sample, key)])

    h = HintManager(get_hint(sample[1]))
    print("Hint:", h.use(), "| second try:", h.use(), "| penalty:", h.penalty)
