# art.py - Hangman drawing (task 6)
# 7 stages: index 0 = no mistakes, index 6 = game lost

STAGES = [
r"""
  +---+
  |   |
      |
      |
      |
      |
=========""",
r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========""",
r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========""",
r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========""",
]


def get_stage(wrong_count, max_tries=6):
    """Return the drawing that matches the number of wrong guesses.

    - 0 mistakes -> empty gallows (STAGES[0])
    - the first mistake always changes the drawing
    - the full hanged man (last stage) appears only when wrong_count >= max_tries
    - works with any max_tries (4, 6, 8, ...)
    """
    if max_tries < 1:
        raise ValueError("max_tries must be at least 1")

    wrong_count = max(0, wrong_count)

    if wrong_count == 0:
        return STAGES[0]
    if wrong_count >= max_tries:
        return STAGES[-1]

    # mistakes 1 .. max_tries-1 are spread over stages 1 .. len(STAGES)-2
    middle = len(STAGES) - 2
    if max_tries == 1:
        return STAGES[1]
    index = 1 + (wrong_count - 1) * middle // (max_tries - 1)
    return STAGES[index]


# runs only when you run this file directly (for testing)
if __name__ == "__main__":
    for tries in (4, 6, 8):
        print("=" * 20, "max_tries =", tries, "=" * 20)
        for i in range(tries + 1):
            print("Wrong guesses:", i)
            print(get_stage(i, tries))
