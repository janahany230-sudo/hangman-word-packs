# ui.py
"""ui.py - CLI for the word game.

Only the interface lives here. Game logic, levels, art, scoring and word
loading come from the teammates' modules. main.py calls run().
"""

from game import Game
from art import get_stage
from levels import list_levels, get_level, get_hint
from scoring import calculate_score, save_score, show_leaderboard
from loader import list_packs, get_random_word

# Attempts per level (easy 8, medium 6, hard 4).
LEVEL_ATTEMPTS = {"easy": 8, "medium": 6, "hard": 4}


# ---------- input helpers ----------

def read_letter(prompt, allowed=None):
    """Ask until the user types exactly one letter (no digits, no symbols).

    If `allowed` is given, the letter must be one of them (case-insensitive).
    """
    while True:
        value = input(prompt).strip()
        if len(value) != 1:
            print("Enter ONE letter only.")
        elif not value.isalpha():
            print("Letters only, no numbers or symbols.")
        elif allowed is not None and value.lower() not in allowed:
            print("Choose one of: " + ", ".join(k.upper() for k in allowed))
        else:
            return value.lower()


def ask_play_again():
    return read_letter("Play again? (Y/N): ", allowed=["y", "n"]) == "y"


# ---------- menus ----------

def main_menu():
    print("\n=== MAIN MENU ===")
    print("S) Start")
    print("T) Statistics")
    print("X) Exit")
    return read_letter("> ", allowed=["s", "t", "x"])


def choose_pack():
    """Pick a word pack (loaded from the JSON wordpacks folder via loader)."""
    packs = list(list_packs())
    letters = [chr(ord("a") + i) for i in range(len(packs))]
    print("\n=== CHOOSE PACK ===")
    for letter, pack in zip(letters, packs):
        print(f"{letter.upper()}) {pack}")
    choice = read_letter("> ", allowed=letters)
    return packs[letters.index(choice)]


def choose_level():
    levels = [str(l).lower() for l in list_levels()]
    letters = [name[0] for name in levels]
    print("\n=== CHOOSE LEVEL ===")
    for letter, name in zip(letters, levels):
        print(f"{letter.upper()}) {name.capitalize()} ({LEVEL_ATTEMPTS[name]} attempts)")
    choice = read_letter("> ", allowed=letters)
    return levels[letters.index(choice)]


# ---------- gameplay ----------

def show_state(game, level):
    attempts_left = game.attempts_left
    wrong_count = LEVEL_ATTEMPTS[level] - attempts_left
    print(get_stage(wrong_count, LEVEL_ATTEMPTS[level]))
    print("\nWord:", " ".join(game.display))
    print("Wrong letters:", " ".join(game.wrong_letters) or "-")
    print("Attempts left:", attempts_left)


def play_round(pack, level):
    word = get_random_word(pack)
    game = Game(word, LEVEL_ATTEMPTS[level])

    while not game.is_won and not game.is_lost:
        show_state(game, level)
        raw = input("Guess a letter (? for hint): ").strip()
        if raw == "?":
            print("Hint:", get_hint(word, level))
            continue
        if len(raw) != 1 or not raw.isalpha():
            print("Enter ONE letter only, no numbers or symbols.")
            continue
        if game.guess(raw.lower()) is False:
            print("Wrong letter or already tried.")

    show_state(game, level)
    return game, word


def show_win(word, score):
    print("\n*************************")
    print("        YOU WIN!         ")
    print("*************************")
    print(f"The word was: {word}")
    print(f"Score: {score}")


def show_lose(word):
    print("\n-------------------------")
    print("        YOU LOSE         ")
    print("-------------------------")
    print(f"The word was: {word}")


def start_game():
    pack = choose_pack()
    level = choose_level()
    while True:
        game, word = play_round(pack, level)
        if game.is_won:
            score = calculate_score(game, level)
            show_win(word, score)
            name = input("Your name for the leaderboard: ").strip() or "Player"
            save_score(name, score)
        else:
            show_lose(word)
        if not ask_play_again():
            break


def run():
    """Entry point used by main.py."""
    while True:
        choice = main_menu()
        if choice == "s":
            start_game()
        elif choice == "t":
            show_leaderboard()
        else:
            print("Goodbye!")
            break
