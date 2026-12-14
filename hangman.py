from dataclasses import dataclass
from pathlib import Path
import random
from typing import Dict, List, Optional, Tuple


PACKS_DIR = Path("word-packs")

DEFAULT_WORD_PACKS: Dict[str, List[str]] = {
    "animals": [
        "elephant",
        "giraffe",
        "cheetah",
        "dolphin",
        "kangaroo",
        "flamingo",
        "crocodile",
        "hedgehog",
    ],
    "technology": [
        "algorithm",
        "database",
        "compiler",
        "protocol",
        "keyboard",
        "encryption",
        "interface",
        "variable",
    ],
    "countries": [
        "canada",
        "brazil",
        "germany",
        "morocco",
        "japan",
        "portugal",
        "argentina",
        "thailand",
    ],
}

GALLOWS_STAGES: List[str] = [
    """
      +---+
      |   |
          |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     /    |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     / \\  |
          |
    =========
    """,
]


@dataclass
class DifficultyConfig:
    name: str
    max_attempts: int
    base_points: int
    correct_letter_points: int
    hint_cost: int


DIFFICULTY_LEVELS: Dict[str, DifficultyConfig] = {
    "easy": DifficultyConfig(
        name="Easy",
        max_attempts=8,
        base_points=100,
        correct_letter_points=15,
        hint_cost=25,
    ),
    "medium": DifficultyConfig(
        name="Medium",
        max_attempts=6,
        base_points=150,
        correct_letter_points=20,
        hint_cost=35,
    ),
    "hard": DifficultyConfig(
        name="Hard",
        max_attempts=5,
        base_points=220,
        correct_letter_points=30,
        hint_cost=50,
    ),
}


@dataclass
class PlayerStatistics:
    wins: int = 0
    losses: int = 0
    total_points: int = 0

    def record_win(self, points_earned: int) -> None:
        self.wins += 1
        self.total_points += points_earned

    def record_loss(self, points_earned: int) -> None:
        self.losses += 1
        self.total_points += points_earned


class WordPackLoader:
    def __init__(self, packs_directory: Path = PACKS_DIR) -> None:
        self.packs_directory = packs_directory

    def load_packs(self) -> Dict[str, List[str]]:
        packs: Dict[str, List[str]] = {}

        if self.packs_directory.exists() and self.packs_directory.is_dir():
            for txt_file in sorted(self.packs_directory.glob("*.txt")):
                words = self._parse_words_from_file(txt_file)
                if words:
                    pack_name = txt_file.stem.strip().lower()
                    packs[pack_name] = words

        if not packs:
            return {
                name: [w.lower() for w in words]
                for name, words in DEFAULT_WORD_PACKS.items()
            }

        return packs

    @staticmethod
    def _parse_words_from_file(file_path: Path) -> List[str]:
        valid_words: List[str] = []
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError:
            return []

        for raw_line in content.splitlines():
            word = raw_line.strip().lower()
            if word and word.isalpha() and word.isascii():
                valid_words.append(word)

        return valid_words


class Game:
    def __init__(
        self,
        secret_word: str,
        pack_name: str,
        difficulty: DifficultyConfig,
    ) -> None:
        self.secret_word = secret_word.lower()
        self.pack_name = pack_name
        self.difficulty = difficulty
        self.max_attempts = difficulty.max_attempts
        self.wrong_attempts = 0
        self.guessed_letters: List[str] = []
        self.wrong_letters: List[str] = []
        self.points = difficulty.base_points
        self.hints_used = 0

    def get_masked_word(self) -> str:
        return " ".join(
            ch if ch in self.guessed_letters else "_"
            for ch in self.secret_word
        )

    def get_stage_art(self) -> str:
        total_stages = len(GALLOWS_STAGES) - 1
        if self.max_attempts <= 0:
            return GALLOWS_STAGES[-1]
        stage_index = min(
            total_stages,
            round((self.wrong_attempts / self.max_attempts) * total_stages),
        )
        return GALLOWS_STAGES[stage_index]

    @property
    def remaining_attempts(self) -> int:
        return max(0, self.max_attempts - self.wrong_attempts)

    def is_won(self) -> bool:
        return all(ch in self.guessed_letters for ch in self.secret_word)

    def is_lost(self) -> bool:
        return self.wrong_attempts >= self.max_attempts

    def is_over(self) -> bool:
        return self.is_won() or self.is_lost()

    @staticmethod
    def validate_letter_input(user_input: str) -> Tuple[bool, str]:
        cleaned = user_input.strip().lower()
        if len(cleaned) != 1:
            return False, "Please enter exactly one character."
        if not ("a" <= cleaned <= "z"):
            return False, "Invalid input. Enter a single English letter (A-Z) without numbers or symbols."
        return True, cleaned

    def guess_letter(self, letter: str) -> Tuple[bool, str]:
        normalized = letter.lower()
        if normalized in self.guessed_letters or normalized in self.wrong_letters:
            return False, f"You have already guessed the letter '{normalized.upper()}'."

        if normalized in self.secret_word:
            self.guessed_letters.append(normalized)
            self.points += self.difficulty.correct_letter_points
            return True, (
                f"Good guess! '{normalized.upper()}' is in the word "
                f"(+{self.difficulty.correct_letter_points} points)."
            )

        self.wrong_attempts += 1
        self.wrong_letters.append(normalized)
        return False, (
            f"Wrong guess! '{normalized.upper()}' is not in the word. "
            f"Attempts left: {self.remaining_attempts}."
        )

    def use_hint(self) -> Tuple[bool, str]:
        unrevealed = [
            ch for ch in self.secret_word if ch not in self.guessed_letters
        ]
        if len(unrevealed) <= 1:
            return False, "Hint unavailable when only one or zero letters remain."

        chosen_letter = random.choice(unrevealed)
        self.guessed_letters.append(chosen_letter)
        self.points -= self.difficulty.hint_cost
        self.hints_used += 1
        return True, (
            f"Hint used! Revealed letter '{chosen_letter.upper()}' "
            f"(-{self.difficulty.hint_cost} points)."
        )


class HangmanCLI:
    def __init__(self) -> None:
        self.pack_loader = WordPackLoader()
        self.stats = PlayerStatistics()

    def run(self) -> None:
        while True:
            self._print_main_menu()
            choice = input("Select an option (1-3): ").strip()

            if choice == "1":
                self._start_session()
            elif choice == "2":
                self._display_statistics()
            elif choice == "3":
                print("\nThank you for playing Hangman. Goodbye!")
                break
            else:
                print("\nInvalid selection. Please choose 1, 2, or 3.")

    def _print_main_menu(self) -> None:
        print("\n" + "=" * 42)
        print("            HANGMAN - MAIN MENU")
        print("=" * 42)
        print("1. Start")
        print("2. Statistics")
        print("3. Exit")
        print("=" * 42)

    def _display_statistics(self) -> None:
        total_games = self.stats.wins + self.stats.losses
        win_rate = (self.stats.wins / total_games * 100) if total_games > 0 else 0.0

        print("\n" + "-" * 42)
        print("              PLAYER STATISTICS")
        print("-" * 42)
        print(f"Games Played : {total_games}")
        print(f"Wins         : {self.stats.wins}")
        print(f"Losses       : {self.stats.losses}")
        print(f"Win Rate     : {win_rate:.1f}%")
        print(f"Total Points : {self.stats.total_points}")
        print("-" * 42)
        input("Press Enter to return to the main menu...")

    def _choose_word_pack(self, packs: Dict[str, List[str]]) -> Optional[Tuple[str, List[str]]]:
        pack_names = list(packs.keys())
        print("\nAvailable Word Packs:")
        for idx, name in enumerate(pack_names, start=1):
            print(f"  {idx}. {name} ({len(packs[name])} words)")

        while True:
            selection = input(f"Choose a word pack (1-{len(pack_names)}) or 'b' to go back: ").strip().lower()
            if selection == "b":
                return None
            if selection.isdigit():
                index = int(selection) - 1
                if 0 <= index < len(pack_names):
                    chosen_name = pack_names[index]
                    return chosen_name, packs[chosen_name]
            print("Invalid word pack selection. Try again.")

    def _choose_difficulty(self) -> Optional[DifficultyConfig]:
        print("\nSelect Difficulty Level:")
        print("  1. Easy   (8 attempts, 100 base points, +15/letter, -25/hint)")
        print("  2. Medium (6 attempts, 150 base points, +20/letter, -35/hint)")
        print("  3. Hard   (5 attempts, 220 base points, +30/letter, -50/hint)")

        level_map = {
            "1": "easy",
            "easy": "easy",
            "2": "medium",
            "medium": "medium",
            "3": "hard",
            "hard": "hard",
        }

        while True:
            choice = input("Enter difficulty (easy/medium/hard or 1-3) or 'b' to go back: ").strip().lower()
            if choice == "b":
                return None
            if choice in level_map:
                return DIFFICULTY_LEVELS[level_map[choice]]
            print("Invalid difficulty level. Please choose easy, medium, or hard.")

    def _start_session(self) -> None:
        packs = self.pack_loader.load_packs()
        selected_pack = self._choose_word_pack(packs)
        if selected_pack is None:
            return

        pack_name, words = selected_pack
        difficulty = self._choose_difficulty()
        if difficulty is None:
            return

        while True:
            secret_word = random.choice(words)
            game = Game(
                secret_word=secret_word,
                pack_name=pack_name,
                difficulty=difficulty,
            )
            self._play_single_round(game)

            if not self._ask_play_again():
                break

    def _play_single_round(self, game: Game) -> None:
        status_message = "Game started! Type a letter (A-Z) or 'hint' to reveal a letter."

        while not game.is_over():
            print("\n" + "=" * 50)
            print(
                f"Pack: {game.pack_name} | Difficulty: {game.difficulty.name} | "
                f"Points: {game.points}"
            )
            print(f"Attempts Left: {game.remaining_attempts}/{game.max_attempts}")
            print(game.get_stage_art())
            print(f"Word: {game.get_masked_word()}")

            guessed_display = ", ".join(ch.upper() for ch in sorted(game.guessed_letters)) or "None"
            wrong_display = ", ".join(ch.upper() for ch in game.wrong_letters) or "None"
            print(f"Guessed Letters : {guessed_display}")
            print(f"Wrong Guesses   : {wrong_display}")
            print("-" * 50)
            print(f"Status: {status_message}")

            raw_input = input("Enter a letter or 'hint': ").strip()
            if raw_input.lower() == "hint":
                _, status_message = game.use_hint()
                continue

            is_valid, result = game.validate_letter_input(raw_input)
            if not is_valid:
                status_message = result
                continue

            _, status_message = game.guess_letter(result)

        self._show_end_screen(game, status_message)

    def _show_end_screen(self, game: Game, final_message: str) -> None:
        print("\n" + "=" * 50)
        print(game.get_stage_art())
        print(f"Secret Word: {game.secret_word.upper()}")

        if game.is_won():
            completion_bonus = game.remaining_attempts * 10
            final_points = game.points + completion_bonus
            self.stats.record_win(final_points)
            print("RESULT: YOU WON!")
            print(f"Last Action: {final_message}")
            print(f"Remaining Attempts Bonus: +{completion_bonus} points")
            print(f"Final Round Points Earned: {final_points}")
        else:
            final_points = max(0, game.points // 4)
            self.stats.record_loss(final_points)
            print("RESULT: YOU LOST!")
            print(f"Last Action: {final_message}")
            print(f"Consolation Points Earned: {final_points}")

        print(f"Updated Total Points: {self.stats.total_points}")
        print("=" * 50)

    @staticmethod
    def _ask_play_again() -> bool:
        while True:
            answer = input("Play again? (y/n): ").strip().lower()
            if answer in ("y", "yes"):
                return True
            if answer in ("n", "no"):
                return False
            print("Please enter 'y' for yes or 'n' for no.")


if __name__ == "__main__":
    app = HangmanCLI()
    app.run()