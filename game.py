class Game:
    """Hangman game logic only (no print or input)."""

    def __init__(self, word, max_tries):
        word = word.strip().lower()
        if not word:
            raise ValueError("Word must not be empty")
        if max_tries <= 0:
            raise ValueError("max_tries must be greater than zero")

        self.word = word
        self.max_tries = max_tries
        self.tries_left = max_tries
        self.guessed_letters = set()

    @property
    def masked_word(self):
        """Return the word with unguessed letters hidden (e.g. 'a _ _ l e')."""
        return " ".join(
            ch if ch in self.guessed_letters else "_"
            for ch in self.word
        )

    def guess(self, letter):
        """Process a guess and return one of:
        'invalid', 'already_guessed', 'correct', 'wrong'.
        """
        letter = letter.strip().lower()

        # Must be exactly one alphabetic character
        if len(letter) != 1 or not letter.isalpha():
            return "invalid"

        # Repeated guesses do not cost a try
        if letter in self.guessed_letters:
            return "already_guessed"

        self.guessed_letters.add(letter)

        if letter in self.word:
            return "correct"

        self.tries_left -= 1
        return "wrong"

    def is_won(self):
        """Return True if every letter of the word has been guessed."""
        return set(self.word) <= self.guessed_letters

    def is_lost(self):
        """Return True if no tries are left."""
        return self.tries_left <= 0


# ---------- Tests ----------
g = Game("Apple", 3)

assert g.word == "apple"                  # converted to lowercase
assert g.masked_word == "_ _ _ _ _"

assert g.guess("A") == "correct"          # uppercase input is accepted
assert g.masked_word == "a _ _ _ _"

assert g.guess("z") == "wrong"
assert g.tries_left == 2

assert g.guess("z") == "already_guessed"  # repeat does not cost a try
assert g.tries_left == 2

assert g.guess("1") == "invalid"
assert g.guess("ab") == "invalid"
assert g.tries_left == 2

for ch in "pel":
    g.guess(ch)
assert g.is_won() and not g.is_lost()

g2 = Game("cat", 2)
g2.guess("x")
g2.guess("y")
assert g2.is_lost() and not g2.is_won()

print("All tests passed")
