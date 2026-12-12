# ui.py
import random


def get_single_letter(prompt: str, allowed: set[str] | None = None) -> str:
    """
    Validates that the input:
    1. Is not empty
    2. Is a single character (length 1)
    3. Is an alphabetic letter only (no digits, symbols, or spaces)
    4. Matches allowed choices if provided
    """
    while True:
        raw = input(prompt).strip()

        if len(raw) != 1:
            print("❌ Please enter a single letter only.")
            continue

        if not raw.isalpha():
            print("❌ Letters only — no numbers, symbols, or spaces allowed.")
            continue

        ch = raw.upper()
        if allowed is not None and ch not in allowed:
            print(f"❌ Invalid option. Allowed choices: {', '.join(sorted(allowed))}")
            continue

        return ch


def print_main_menu() -> None:
    print("\n" + "=" * 40)
    print("           CLI MAIN MENU")
    print("=" * 40)
    print("  [A] Start Game")
    print("  [S] Statistics")
    print("  [Q] Quit")
    print("=" * 40)


def print_stats(stats: dict) -> None:
    played = stats["played"]
    wins = stats["wins"]
    losses = stats["losses"]
    win_rate = (wins / played * 100) if played > 0 else 0.0

    print("\n" + "-" * 40)
    print("         PLAYER STATISTICS")
    print("-" * 40)
    print(f"  Games Played : {played}")
    print(f"  Wins         : {wins}")
    print(f"  Losses       : {losses}")
    print(f"  Win Rate     : {win_rate:.1f}%")
    print("-" * 40)


def choose_pack() -> str:
    packs = {
        "A": "Animals Pack",
        "B": "Tech & Coding Pack",
        "C": "Geography Pack",
    }
    print("\n--- Choose a Pack ---")
    for key, name in packs.items():
        print(f"  [{key}] {name}")

    choice = get_single_letter("Select pack letter (A/B/C): ", set(packs.keys()))
    return packs[choice]


def choose_level() -> tuple[str, int]:
    """Returns level name and number of allowed attempts."""
    levels = {
        "E": ("Easy", 6),
        "M": ("Medium", 4),
        "H": ("Hard", 3),
    }
    print("\n--- Choose a Level ---")
    for key, (label, attempts) in levels.items():
        print(f"  [{key}] {label} — Attempts: {attempts}")

    choice = get_single_letter("Select level letter (E/M/H): ", set(levels.keys()))
    return levels[choice]


def play_round(pack: str, level_name: str, max_attempts: int) -> bool:
    """
    Secret-letter guessing round from the chosen pack.
    Returns True on win and False on loss.
    """
    word_bank = {
        "Animals Pack": ["LION", "EAGLE", "SHARK", "ZEBRA", "CAMEL"],
        "Tech & Coding Pack": ["PYTHON", "SERVER", "KERNEL", "SCRIPT", "SOCKET"],
        "Geography Pack": ["CAIRO", "NILE", "ANDES", "TOKYO", "SAHARA"],
    }

    secret_word = random.choice(word_bank[pack])
    secret_letter = random.choice(secret_word)

    print(f"\n🚀 Round Started | Pack: {pack} | Level: {level_name}")
    print(f"Hint: The secret word is ({secret_word}) — guess the hidden letter inside it!")

    for attempt in range(1, max_attempts + 1):
        guess = get_single_letter(
            f"Attempt {attempt}/{max_attempts} — Enter a single letter (no numbers): "
        )
        if guess == secret_letter:
            print(f"✨ Correct! The secret letter is '{secret_letter}'.")
            return True
        else:
            print(f"❌ '{guess}' is not the secret letter.")

    print(f"💡 Out of attempts. The secret letter was '{secret_letter}'.")
    return False


def show_end_screen(won: bool) -> None:
    print("\n" + "*" * 40)
    if won:
        print("      🏆 CONGRATULATIONS! YOU WON! 🏆")
    else:
        print("       💀 GAME OVER! YOU LOST. 💀")
    print("*" * 40)


def main() -> None:
    stats = {"played": 0, "wins": 0, "losses": 0}

    while True:
        print_main_menu()
        action = get_single_letter("Choose from menu (A/S/Q): ", {"A", "S", "Q"})

        if action == "Q":
            print("\n👋 Thanks for playing. Goodbye!")
            break

        if action == "S":
            print_stats(stats)
            continue

        if action == "A":
            while True:
                pack = choose_pack()
                level_name, max_attempts = choose_level()

                won = play_round(pack, level_name, max_attempts)
                stats["played"] += 1
                if won:
                    stats["wins"] += 1
                else:
                    stats["losses"] += 1

                show_end_screen(won)

                replay = get_single_letter(
                    "Do you want to play again? (Y for Yes / N for Main Menu): ",
                    {"Y", "N"},
                )
                if replay == "N":
                    break


if __name__ == "__main__":
    main()
