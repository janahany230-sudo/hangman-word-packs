import json
import random
from dataclasses import dataclass
from pathlib import Path
import pytest


# =====================================================================
# 1. منطق اللعبة (Game Logic)
# =====================================================================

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

        if len(letter) != 1 or not letter.isalpha():
            return "invalid"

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


# =====================================================================
# 2. المستويات والتلميحات (Levels & Hints)
# =====================================================================

@dataclass(frozen=True)
class Level:
    key: str
    label: str
    max_tries: int
    min_len: int
    max_len: int | None
    multiplier: int


LEVELS = {
    "easy": Level("easy", "Easy", max_tries=8, min_len=3, max_len=6, multiplier=1),
    "medium": Level("medium", "Medium", max_tries=6, min_len=5, max_len=8, multiplier=2),
    "hard": Level("hard", "Hard", max_tries=4, min_len=7, max_len=None, multiplier=3),
}

DEFAULT_LEVEL = "medium"
HINT_PENALTY = 10
MAX_HINTS = 1


def get_level(key=DEFAULT_LEVEL):
    k = str(key).strip().lower()
    if k not in LEVELS:
        raise ValueError(f"Unknown level '{key}'. Available: {', '.join(LEVELS)}")
    return LEVELS[k]


def list_levels():
    return list(LEVELS.values())


def get_max_tries(key=DEFAULT_LEVEL):
    return get_level(key).max_tries


def get_multiplier(key=DEFAULT_LEVEL):
    return get_level(key).multiplier


def _word_text(entry):
    if isinstance(entry, dict):
        return str(entry.get("word", ""))
    return str(entry)


def is_valid_length(word, key=DEFAULT_LEVEL):
    level = get_level(key)
    n = len(word.strip())
    if n < level.min_len:
        return False
    return level.max_len is None or n <= level.max_len


def filter_words(words, key=DEFAULT_LEVEL):
    filtered = [w for w in words if is_valid_length(_word_text(w), key)]
    return filtered if filtered else list(words)


class HintManager:
    """Tracks the single hint a player may use in one game."""

    def __init__(self, hint_text, max_hints=MAX_HINTS, penalty=HINT_PENALTY):
        self.hint_text = (hint_text or "").strip()
        self.max_hints = max_hints
        self.penalty_per_hint = penalty
        self.used = 0

    def can_use(self):
        return bool(self.hint_text) and self.used < self.max_hints

    def use(self):
        if not self.can_use():
            return None
        self.used += 1
        return self.hint_text

    @property
    def hints_left(self):
        return max(0, self.max_hints - self.used) if self.hint_text else 0

    @property
    def penalty(self):
        return self.used * self.penalty_per_hint


def get_hint(entry):
    if isinstance(entry, dict):
        return str(entry.get("hint", "")).strip()
    return ""


# =====================================================================
# 3. باقات الكلمات ولودر الباقات (Word Packs & Loader)
# =====================================================================

ALL_PACKS_DATA = {
    "programming": [
        {"word": "python", "hint": "A language named after a snake"},
        {"word": "variable", "hint": "It stores a value"},
        {"word": "function", "hint": "A block of code you call"},
        {"word": "loop", "hint": "Repeats the same steps"},
        {"word": "string", "hint": "Text inside quotes"},
        {"word": "integer", "hint": "A whole number"},
        {"word": "boolean", "hint": "True or false"},
        {"word": "array", "hint": "An ordered list of items"},
        {"word": "compiler", "hint": "Translates code into machine language"},
        {"word": "debug", "hint": "Find and fix errors"},
        {"word": "algorithm", "hint": "Step by step solution to a problem"},
        {"word": "syntax", "hint": "The grammar rules of a language"},
        {"word": "class", "hint": "A blueprint for objects"},
        {"word": "object", "hint": "An instance of a class"},
        {"word": "module", "hint": "A file of reusable code"},
        {"word": "import", "hint": "Brings a module into your code"},
        {"word": "return", "hint": "Sends a value back from a function"},
        {"word": "keyword", "hint": "A reserved word like if or for"},
        {"word": "operator", "hint": "A symbol like plus or equals"},
        {"word": "comment", "hint": "A note the program ignores"},
        {"word": "recursion", "hint": "A function that calls itself"},
        {"word": "dictionary", "hint": "Stores key and value pairs"},
        {"word": "tuple", "hint": "An ordered list that cannot change"},
        {"word": "index", "hint": "The position of an item"},
        {"word": "input", "hint": "Data that goes into the program"},
        {"word": "output", "hint": "What the program produces"},
        {"word": "github", "hint": "Where code is stored online"},
        {"word": "branch", "hint": "A separate line of work in git"},
        {"word": "commit", "hint": "Saves a change in git"},
        {"word": "database", "hint": "An organized collection of data"},
    ],
    "movies": [
        {"word": "titanic", "hint": "A ship that sank and a love story"},
        {"word": "avatar", "hint": "The planet Pandora"},
        {"word": "inception", "hint": "A dream inside a dream"},
        {"word": "frozen", "hint": "Elsa and Anna"},
        {"word": "shrek", "hint": "A green ogre"},
        {"word": "gladiator", "hint": "A Roman fighter"},
        {"word": "matrix", "hint": "The red pill and the blue pill"},
        {"word": "joker", "hint": "Batman's enemy"},
        {"word": "avengers", "hint": "Earth's mightiest heroes"},
        {"word": "coco", "hint": "A boy, a guitar and the Day of the Dead"},
        {"word": "up", "hint": "An old man and a house of balloons"},
        {"word": "cars", "hint": "Lightning McQueen and Mater"},
        {"word": "moana", "hint": "A girl who sails across the ocean"},
        {"word": "aladdin", "hint": "A genie in a lamp"},
        {"word": "batman", "hint": "The Dark Knight of Gotham"},
        {"word": "superman", "hint": "Faster than a speeding bullet"},
        {"word": "spiderman", "hint": "Bitten by a radioactive spider"},
        {"word": "jaws", "hint": "A giant shark attacks a beach"},
        {"word": "rocky", "hint": "A boxer from Philadelphia"},
        {"word": "psycho", "hint": "The famous shower scene"},
        {"word": "bambi", "hint": "A young deer in the forest"},
        {"word": "dumbo", "hint": "An elephant that flies with its ears"},
        {"word": "tangled", "hint": "Rapunzel and her long hair"},
        {"word": "zootopia", "hint": "A rabbit cop and a fox"},
        {"word": "minions", "hint": "Yellow helpers with goggles"},
        {"word": "ratatouille", "hint": "A rat who becomes a chef"},
        {"word": "madagascar", "hint": "Zoo animals on an island"},
        {"word": "gravity", "hint": "Lost in space after an accident"},
        {"word": "interstellar", "hint": "Travel through a wormhole"},
        {"word": "parasite", "hint": "A poor family and a rich house"},
    ],
    "food": [
        {"word": "pizza", "hint": "Italian, with cheese on top"},
        {"word": "burger", "hint": "A meat sandwich"},
        {"word": "koshari", "hint": "An Egyptian dish of rice, lentils and pasta"},
        {"word": "falafel", "hint": "Fried balls of chickpeas"},
        {"word": "shawarma", "hint": "Meat roasted on a spit"},
        {"word": "pasta", "hint": "Spaghetti and macaroni"},
        {"word": "sushi", "hint": "A Japanese dish with fish and rice"},
        {"word": "salad", "hint": "Fresh vegetables in a bowl"},
        {"word": "chocolate", "hint": "Sweet and made from cocoa"},
        {"word": "cheese", "hint": "Made from milk and goes on pizza"},
        {"word": "bread", "hint": "Baked from flour"},
        {"word": "rice", "hint": "Small white grains"},
        {"word": "chicken", "hint": "Poultry you roast or grill"},
        {"word": "soup", "hint": "A warm liquid dish"},
        {"word": "sandwich", "hint": "Filling between two slices of bread"},
        {"word": "pancake", "hint": "Flat and round, eaten with syrup"},
        {"word": "waffle", "hint": "It has squares and goes with syrup"},
        {"word": "icecream", "hint": "Cold and sweet, it melts fast"},
        {"word": "cake", "hint": "Baked for birthdays"},
        {"word": "donut", "hint": "Round with a hole in the middle"},
        {"word": "tomato", "hint": "Red and used in sauce"},
        {"word": "potato", "hint": "Used to make fries"},
        {"word": "banana", "hint": "Long and yellow"},
        {"word": "apple", "hint": "A red or green fruit"},
        {"word": "orange", "hint": "A citrus fruit and a colour"},
        {"word": "mango", "hint": "A sweet tropical fruit"},
        {"word": "strawberry", "hint": "Red with tiny seeds"},
        {"word": "honey", "hint": "Sweet and made by bees"},
        {"word": "yogurt", "hint": "Creamy and made from milk"},
        {"word": "omelette", "hint": "Eggs beaten and fried"},
    ],
    "countries": [
        {"word": "egypt", "hint": "Home of the pyramids"},
        {"word": "france", "hint": "The Eiffel Tower is here"},
        {"word": "japan", "hint": "Land of the rising sun"},
        {"word": "brazil", "hint": "Football and samba"},
        {"word": "canada", "hint": "A maple leaf on its flag"},
        {"word": "germany", "hint": "Beer and luxury cars"},
        {"word": "italy", "hint": "Shaped like a boot"},
        {"word": "spain", "hint": "Flamenco and paella"},
        {"word": "china", "hint": "Home of the Great Wall"},
        {"word": "india", "hint": "Home of the Taj Mahal"},
        {"word": "russia", "hint": "The largest country in the world"},
        {"word": "australia", "hint": "Kangaroos and the Great Barrier Reef"},
        {"word": "mexico", "hint": "Tacos and ancient pyramids"},
        {"word": "argentina", "hint": "Home of tango"},
        {"word": "turkey", "hint": "Istanbul and the Bosphorus"},
        {"word": "greece", "hint": "Birthplace of democracy"},
        {"word": "norway", "hint": "Land of the fjords"},
        {"word": "sweden", "hint": "Home of IKEA"},
        {"word": "morocco", "hint": "Marrakesh and the Atlas Mountains"},
        {"word": "jordan", "hint": "Petra and the Dead Sea"},
        {"word": "kenya", "hint": "Safaris and long distance runners"},
        {"word": "nigeria", "hint": "Africa's most populous country"},
        {"word": "peru", "hint": "Machu Picchu is here"},
        {"word": "chile", "hint": "The longest country in the world"},
        {"word": "portugal", "hint": "Lisbon and port wine"},
        {"word": "ireland", "hint": "The Emerald Isle"},
        {"word": "poland", "hint": "Warsaw and the Baltic coast"},
        {"word": "thailand", "hint": "Bangkok and tropical beaches"},
        {"word": "vietnam", "hint": "Hanoi and Ha Long Bay"},
        {"word": "switzerland", "hint": "Alps, chocolate and watches"},
    ],
    "animals": [
        {"word": "elephant", "hint": "The largest land animal"},
        {"word": "giraffe", "hint": "It has a very long neck"},
        {"word": "penguin", "hint": "A bird that cannot fly and lives on ice"},
        {"word": "dolphin", "hint": "Smart and lives in the sea"},
        {"word": "kangaroo", "hint": "It hops and has a pouch"},
        {"word": "tiger", "hint": "A big striped cat"},
        {"word": "lion", "hint": "King of the jungle"},
        {"word": "zebra", "hint": "A horse with black and white stripes"},
        {"word": "monkey", "hint": "Loves bananas and climbs trees"},
        {"word": "camel", "hint": "Has a hump and lives in the desert"},
        {"word": "rabbit", "hint": "Long ears and it hops"},
        {"word": "turtle", "hint": "Carries its shell on its back"},
        {"word": "eagle", "hint": "A sharp eyed bird of prey"},
        {"word": "shark", "hint": "A dangerous fish with sharp teeth"},
        {"word": "whale", "hint": "The largest animal in the ocean"},
        {"word": "crocodile", "hint": "A reptile with a big bite"},
        {"word": "hippo", "hint": "A huge animal that lives in rivers"},
        {"word": "panda", "hint": "Black and white and eats bamboo"},
        {"word": "wolf", "hint": "Howls and lives in a pack"},
        {"word": "fox", "hint": "Clever, with a bushy tail"},
        {"word": "horse", "hint": "You ride it and it gallops"},
        {"word": "donkey", "hint": "Like a small horse with long ears"},
        {"word": "sheep", "hint": "Wool comes from it"},
        {"word": "goat", "hint": "Climbs rocks and has horns"},
        {"word": "chicken", "hint": "Poultry you roast or grill"},
        {"word": "octopus", "hint": "It has eight arms"},
        {"word": "butterfly", "hint": "It was once a caterpillar"},
        {"word": "bat", "hint": "The only mammal that flies"},
        {"word": "cheetah", "hint": "The fastest land animal"},
        {"word": "gorilla", "hint": "The largest ape"},
    ],
}

PACK_NAMES = ["programming", "movies", "food", "countries", "animals"]
PACKS_DIR = Path(__file__).parent / "word_packs"


class PackError(Exception):
    """Error while loading a word pack."""


def list_packs(packs_dir=PACKS_DIR):
    packs_dir = Path(packs_dir)
    if not packs_dir.is_dir():
        raise PackError(f"Pack folder not found: {packs_dir}")
    packs = sorted(p.stem for p in packs_dir.glob("*.json"))
    if not packs:
        raise PackError("No word packs found.")
    return packs


def load_pack(pack, packs_dir=PACKS_DIR):
    path = Path(packs_dir) / f"{pack}.json"
    if not path.is_file():
        raise PackError(f"Pack '{pack}' not found.")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise PackError(f"Invalid JSON in '{pack}': {e}")
    except OSError as e:
        raise PackError(f"Cannot open pack '{pack}': {e}")

    raw = data.get("words") if isinstance(data, dict) else data
    if not isinstance(raw, list) or not raw:
        raise PackError(f"Pack '{pack}' is empty or invalid.")

    words = []
    seen = set()
    for item in raw:
        if isinstance(item, str):
            item = {"word": item}
        if not isinstance(item, dict):
            continue
        word = str(item.get("word", "")).strip().lower()
        if not word or not word.isalpha() or word in seen:
            continue
        seen.add(word)
        words.append({
            "word": word,
            "hint": str(item.get("hint", "")).strip(),
        })

    if not words:
        raise PackError(f"No valid words in pack '{pack}'.")
    return words


def get_random_word(pack, level=DEFAULT_LEVEL, packs_dir=PACKS_DIR):
    try:
        level_obj = get_level(level)
    except ValueError as e:
        raise PackError(str(e)) from e

    words = load_pack(pack, packs_dir)
    candidates = filter_words(words, level_obj.key)
    return random.choice(candidates)


# =====================================================================
# 4. الاختبارات المتكاملة ورا بعض (Sequential Pytest Suite)
# =====================================================================

@pytest.fixture
def packs_dir(tmp_path):
    folder = tmp_path / "word_packs"
    folder.mkdir()
    for pack_name, words in ALL_PACKS_DATA.items():
        file_path = folder / f"{pack_name}.json"
        file_path.write_text(
            json.dumps({"pack": pack_name, "words": words}, ensure_ascii=False),
            encoding="utf-8",
        )
    return folder


def test_01_game_logic_flow():
    g = Game("Apple", 3)
    assert g.word == "apple"
    assert g.masked_word == "_ _ _ _ _"
    assert g.guess("A") == "correct"
    assert g.masked_word == "a _ _ _ _"
    assert g.guess("z") == "wrong"
    assert g.tries_left == 2
    assert g.guess("z") == "already_guessed"
    assert g.tries_left == 2
    assert g.guess("1") == "invalid"
    assert g.guess("ab") == "invalid"
    assert g.guess("") == "invalid"

    for ch in "ple":
        g.guess(ch)
    assert g.is_won()
    assert not g.is_lost()

    loser = Game("cat", 2)
    loser.guess("x")
    loser.guess("y")
    assert loser.is_lost()
    assert not loser.is_won()

    with pytest.raises(ValueError):
        Game("", 3)
    with pytest.raises(ValueError):
        Game("cat", 0)


def test_02_levels_and_hints_flow():
    assert DEFAULT_LEVEL == "medium"
    assert [lv.key for lv in list_levels()] == ["easy", "medium", "hard"]
    assert get_level("EASY") == LEVELS["easy"]
    assert get_max_tries("easy") == 8
    assert get_max_tries("medium") == 6
    assert get_max_tries("hard") == 4
    assert get_multiplier("easy") == 1
    assert get_multiplier("medium") == 2
    assert get_multiplier("hard") == 3

    with pytest.raises(ValueError):
        get_level("impossible")

    assert is_valid_length("cat", "easy")
    assert not is_valid_length("elephant", "easy")
    assert is_valid_length("elephant", "hard")

    sample = [
        {"word": "cat", "hint": "Meow"},
        {"word": "tiger", "hint": "Striped"},
        {"word": "elephant", "hint": "Trunk"},
    ]
    assert [w["word"] for w in filter_words(sample, "easy")] == ["cat", "tiger"]
    assert len(filter_words([{"word": "elephant", "hint": "Trunk"}], "easy")) == 1

    hm = HintManager(get_hint(sample[2]))
    assert hm.can_use()
    assert hm.hints_left == 1
    assert hm.penalty == 0
    assert hm.use() == "Trunk"
    assert not hm.can_use()
    assert hm.hints_left == 0
    assert hm.penalty == HINT_PENALTY
    assert hm.use() is None


@pytest.mark.parametrize("pack_name", PACK_NAMES)
def test_03_all_word_packs_and_loader(packs_dir, pack_name):
    assert list_packs(packs_dir) == sorted(PACK_NAMES)
    loaded = load_pack(pack_name, packs_dir)
    expected = ALL_PACKS_DATA[pack_name]
    assert loaded == expected
    assert all(item["word"].isalpha() and item["word"].islower() and item["hint"] for item in loaded)

    for level in ("easy", "medium", "hard"):
        allowed = {w["word"] for w in filter_words(loaded, level)}
        for _ in range(10):
            picked = get_random_word(pack_name, level=level, packs_dir=packs_dir)
            assert picked["word"] in allowed


def test_04_loader_errors_and_full_integration(tmp_path, packs_dir):
    with pytest.raises(PackError):
        list_packs(tmp_path / "missing")
    with pytest.raises(PackError):
        load_pack("unknown_pack", packs_dir)
    with pytest.raises(PackError):
        get_random_word("animals", level="expert", packs_dir=packs_dir)

    chosen = get_random_word("animals", level="easy", packs_dir=packs_dir)
    g = Game(chosen["word"], max_tries=get_max_tries("easy"))
    assert g.word == chosen["word"]
    assert g.tries_left == 8
    assert len(g.masked_word.split()) == len(chosen["word"])
