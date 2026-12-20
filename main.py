"""Hangman CLI: connects the game logic, loader, levels and scoring."""

from game import Game
from levels import get_max_tries
from loader import PackError, get_random_word, list_packs
from scoring import calculate_score, save_score, show_leaderboard

LEVELS = ["easy", "medium", "hard"]

MESSAGES = {
    "correct": "Correct!",
    "wrong": "Wrong letter.",
    "already_guessed": "You already tried that letter.",
    "invalid": "Please enter a single letter.",
}


def choose(options):
    """Show numbered options and return the one the user picks."""
    for i, option in enumerate(options, start=1):
        print(f"  {i}. {option}")
    while True:
        choice = input("Your choice: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print("Invalid choice, try again.")


def play_round():
    """Play one full game, then save the score if the player won."""
    print("\nChoose a word pack:")
    try:
        pack = choose(list_packs())
        print("\nChoose a level:")
        level = choose(LEVELS)
        entry = get_random_word(pack, level)
    except PackError as error:
        print("Error:", error)
        return

    game = Game(entry["word"], get_max_tries(level))
    hint_used = False
    last_message = None
    print(f"\nCategory: {pack}")

    while not game.is_won() and not game.is_lost():
        print(f"\nWord: {game.masked_word}")
        print(f"Tries left: {game.tries_left}")
        print("Guessed:", " ".join(sorted(game.guessed_letters)))
        if last_message:
            print(last_message)
        letter = input("Guess a letter (? for a hint): ").strip()

        while letter == "?":
            hint_used = True
            print("Hint:", entry.get("hint", "No hint available."))
            letter = input("Guess a letter (? for a hint): ").strip()

        last_message = MESSAGES[game.guess(letter)]

    if last_message:
        print(last_message)

    if game.is_won():
        score = calculate_score(game.tries_left, level, hint_used)
        print(f"\nYou won! The word was '{game.word}'. Score: {score}")
        name = input("Your name: ").strip() or "Player"
        save_score(name, score, pack, level)
    else:
        print(f"\nYou lost. The word was '{game.word}'.")


def main():
    while True:
        print("\n=== HANGMAN ===")
        action = choose(["Play", "Leaderboard", "Quit"])
        if action == "Play":
            play_round()
        elif action == "Leaderboard":
            show_leaderboard()
        else:
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()