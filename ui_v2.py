"""ui.py - Command-line interface for the Hangman game (Role 5).

This file only handles menus, input and printing. All the real work is done
by the other modules:

    loader.py   -> list_packs, load_pack          (word packs)
    levels.py   -> list_levels, get_level, filter_words, HintManager
    game.py     -> Game                           (guess logic)
    art.py      -> get_stage                      (hangman drawing)
    scoring.py  -> calculate_score, save_score, show_leaderboard

main.py starts the game by calling run().
"""

import random

from art import get_stage
from game import Game
from levels import HintManager, filter_words, get_level, list_levels
from loader import PackError, list_packs, load_pack
from scoring import calculate_score, save_score, show_leaderboard

LINE = "=" * 44
HINT_WORDS = ("?", "hint")
QUIT_WORDS = ("0", "quit", "exit")

# Results of the current session (reset every time the program starts).
session = {"played": 0, "wins": 0, "losses": 0, "points": 0}


# ---------------------------------------------------------------- input helpers
def ask(prompt):
    """Read a line from the player (stripped)."""
    return input(prompt).strip()


def choose(title, options):
    """Show a numbered list and return the chosen index, or None for 'back'.

    Keeps asking until the player types a valid number or 'b'.
    """
    print("\n" + title)
    for number, text in enumerate(options, start=1):
        print(f"  {number}. {text}")
    print("  b. Back")

    while True:
        raw = ask("Your choice: ").lower()
        if raw == "b":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print(f"Please enter a number from 1 to {len(options)}, or 'b'.")


def ask_yes_no(prompt):
    while True:
        answer = ask(prompt + " (y/n): ").lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type 'y' or 'n'.")


# --------------------------------------------------------------------- menus
def print_main_menu():
    print("\n" + LINE)
    print("               HANGMAN")
    print(LINE)
    print("  1. Play")
    print("  2. Statistics and leaderboard")
    print("  3. Quit")
    print(LINE)


def pick_pack():
    """Let the player choose a word pack. Returns the pack name or None."""
    try:
        packs = list_packs()
    except PackError as error:
        print(f"\nCould not load word packs: {error}")
        return None
    index = choose("Choose a word pack:", [name.capitalize() for name in packs])
    return None if index is None else packs[index]


def pick_level():
    """Let the player choose a difficulty. Returns a Level or None."""
    levels = list_levels()
    labels = [
        f"{lv.label}  ({lv.max_tries} tries, score x{lv.multiplier})"
        for lv in levels
    ]
    index = choose("Choose a difficulty:", labels)
    return None if index is None else levels[index]


def pick_word(pack, level):
    """Pick a random {'word', 'hint'} entry that fits the level's length."""
    words = load_pack(pack)
    candidates = filter_words(words, level.key)
    return random.choice(candidates)


# ---------------------------------------------------------------- one round
def show_board(game, wrong_letters, hint_text):
    wrong_count = game.max_tries - game.tries_left
    print("\n" + LINE)
    print(get_stage(wrong_count, game.max_tries))
    print(f"Word:        {game.masked_word}")
    print(f"Tries left:  {game.tries_left} / {game.max_tries}")
    shown = ", ".join(sorted(wrong_letters)) if wrong_letters else "-"
    print(f"Wrong:       {shown}")
    if hint_text:
        print(f"Hint:        {hint_text}")


def play_round(pack, level):
    """Play one round. Returns (won, score)."""
    entry = pick_word(pack, level)
    game = Game(entry["word"], level.max_tries)
    hints = HintManager(entry.get("hint", ""))
    wrong_letters = []
    hint_text = ""

    print(f"\nPack: {pack.capitalize()}   Level: {level.label}")
    print("Type a letter to guess, '?' for a hint (costs points), '0' to give up.")

    while not (game.is_won() or game.is_lost()):
        show_board(game, wrong_letters, hint_text)
        raw = ask("Guess a letter: ").lower()

        if raw in QUIT_WORDS:
            print("You gave up this round.")
            game.tries_left = 0
            break

        if raw in HINT_WORDS:
            used = hints.use()
            if used is None:
                print("No hint available (one hint per round).")
            else:
                hint_text = used
                print("Hint revealed. It will cost you some points.")
            continue

        if len(raw) != 1 or not raw.isalpha():
            print("Please enter a single letter (a-z).")
            continue

        result = game.guess(raw)
        if result == "already_guessed":
            print(f"You already tried '{raw}'.")
        elif result == "correct":
            print(f"Good! '{raw}' is in the word.")
        elif result == "wrong":
            wrong_letters.append(raw)
            print(f"Sorry, '{raw}' is not in the word.")
        else:
            print("Please enter a single letter (a-z).")

    won = game.is_won()
    score = 0
    show_board(game, wrong_letters, hint_text)
    print("\n" + LINE)
    if won:
        score = calculate_score(game.tries_left, level.key, hints.used > 0)
        print(f"YOU WON!  The word was '{game.word}'.")
        print(f"Score: {score}")
    else:
        print(f"GAME OVER.  The word was '{game.word}'.")
    print(LINE)
    return won, score


def record_result(pack, level, won, score):
    """Update session stats and save a winning score to the leaderboard."""
    session["played"] += 1
    if won:
        session["wins"] += 1
        session["points"] += score
        name = ask("Enter your name for the leaderboard: ") or "Player"
        if save_score(name, score, pack, level.key):
            print("You made it to the Top 10!")
    else:
        session["losses"] += 1


def start_game():
    """Choose pack and level, then keep playing rounds until the player stops."""
    pack = pick_pack()
    if pack is None:
        return
    level = pick_level()
    if level is None:
        return

    while True:
        try:
            won, score = play_round(pack, level)
        except PackError as error:
            print(f"\nCould not start the round: {error}")
            return
        record_result(pack, level, won, score)
        if not ask_yes_no("\nPlay again with the same pack and level?"):
            return


# ---------------------------------------------------------------- statistics
def show_statistics():
    played = session["played"]
    rate = (session["wins"] / played * 100) if played else 0.0
    print("\n" + "-" * 44)
    print("           THIS SESSION")
    print("-" * 44)
    print(f"Games played : {played}")
    print(f"Wins         : {session['wins']}")
    print(f"Losses       : {session['losses']}")
    print(f"Win rate     : {rate:.1f}%")
    print(f"Points won   : {session['points']}")
    print("-" * 44)
    show_leaderboard()


# ---------------------------------------------------------------------- run
def run():
    """Main loop of the program (called from main.py)."""
    while True:
        print_main_menu()
        choice = ask("Select an option (1-3): ")

        if choice == "1":
            start_game()
        elif choice == "2":
            show_statistics()
        elif choice == "3":
            print("\nThanks for playing. Goodbye!")
            return
        else:
            print("Please choose 1, 2 or 3.")


if __name__ == "__main__":
    try:
        run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
