import importlib
import os
import sys

from art import get_stage
from game import Game
from hint_manager import get_hint
from levels import get_level, lets_level
from scoring import calculate_score
from show_leaderboard import show_leaderboard

DIFFICULTY_ATTEMPTS = {
    "easy": 8,
    "medium": 6,
    "hard": 4,
}


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def _load_word_loader():
    """إحضار دالة تحميل الباقات/الكلمات من loader أو word_banks دون تضمين كلمات في الكود."""
    candidate_modules = (
        ("loader", ("load_word_banks", "load_packs", "load_words", "get_packs")),
        ("word_banks.loader", ("load_word_banks", "load_packs", "load_words", "get_packs")),
        ("word_banks", ("load_word_banks", "load_packs", "load_words", "get_packs")),
    )
    for mod_name, func_names in candidate_modules:
        try:
            mod = importlib.import_module(mod_name)
        except ImportError:
            continue
        for fn_name in func_names:
            fn = getattr(mod, fn_name, None)
            if callable(fn):
                return fn
    return None


def _normalize_packs(raw_packs) -> dict[str, list]:
    if isinstance(raw_packs, dict):
        return {str(k): list(v) if isinstance(v, (list, tuple, set)) else [v] for k, v in raw_packs.items()}
    if isinstance(raw_packs, (list, tuple)):
        return {str(item): [] for item in raw_packs}
    return {}


def choose_pack() -> tuple[str, list]:
    """اختيار الباقة من المحمّل الخارجي (مجلد json أو word_banks)."""
    loader_fn = _load_word_loader()
    packs: dict[str, list] = {}

    if loader_fn is not None:
        try:
            packs = _normalize_packs(loader_fn())
        except TypeError:
            # بعض المحمّلات تتوقع مسار المجلد
            for folder in ("json", "word_banks"):
                if os.path.isdir(folder):
                    try:
                        packs = _normalize_packs(loader_fn(folder))
                        if packs:
                            break
                    except Exception:
                        continue

    if not packs:
        raise RuntimeError(
            "تعذر تحميل الباقات من loader / word_banks. تأكد من وجود دالة التحميل في الريبو."
        )

    names = list(packs.keys())
    print("\n=== اختيار الباقة ===")
    for idx, name in enumerate(names, start=1):
        print(f"{idx}. {name}")

    while True:
        choice = input("اختر رقم الباقة: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(names):
                selected = names[idx]
                return selected, packs[selected]
        print("⚠️ اختيار غير صحيح، جرّب مرة أخرى.")


def _normalize_level_key(value) -> str:
    if isinstance(value, dict):
        for key in ("name", "level", "difficulty"):
            if key in value:
                value = value[key]
                break
    text = str(value).strip().lower()
    aliases = {
        "1": "easy",
        "easy": "easy",
        "سهل": "easy",
        "2": "medium",
        "medium": "medium",
        "متوسط": "medium",
        "3": "hard",
        "hard": "hard",
        "صعب": "hard",
    }
    return aliases.get(text, "medium")


def choose_level() -> tuple[str, int, object]:
    """اختيار المستوى وضبط المحاولات: سهل 8، متوسط 6، صعب 4."""
    print("\n=== اختيار المستوى ===")
    level_info = None

    try:
        picked = lets_level()
        if picked is not None:
            level_info = get_level(picked) if callable(get_level) else picked
    except TypeError:
        level_info = None

    if level_info is None:
        print("1. سهل (8 محاولات)\n2. متوسط (6 محاولات)\n3. صعب (4 محاولات)")
        mapping = {"1": "easy", "2": "medium", "3": "hard"}
        while True:
            choice = input("اختر رقم المستوى: ").strip()
            if choice in mapping:
                key = mapping[choice]
                level_info = get_level(key) if callable(get_level) else key
                break
            print("⚠️ اختيار غير صحيح، جرّب مرة أخرى.")

    level_key = _normalize_level_key(level_info)
    attempts = DIFFICULTY_ATTEMPTS[level_key]
    return level_key, attempts, level_info


def read_single_letter(prompt: str = "أدخل حرفاً واحداً (أو '?' للتلميح): ") -> str:
    """التحقق من أن الإدخال حرف واحد فقط بدون أرقام أو رموز (مع السماح بـ ? للتلميح)."""
    while True:
        raw = input(prompt).strip()
        if raw == "?":
            return "?"
        if len(raw) != 1 or raw.isdigit() or not raw.isalpha():
            print("⚠️ أدخل حرفاً واحداً فقط بدون أرقام أو رموز.")
            continue
        return raw.lower()


def _get_guessed_letters(game: Game) -> set[str]:
    for attr in ("guessed_letters", "guesses", "used_letters"):
        val = getattr(game, attr, None)
        if isinstance(val, (set, list, tuple)):
            return {str(ch).lower() for ch in val}
    return set()


def _get_word(game: Game) -> str:
    for attr in ("word", "secret_word", "target_word"):
        val = getattr(game, attr, None)
        if isinstance(val, str) and val:
            return val
    return ""


def _get_mistakes(game: Game, max_attempts: int) -> int:
    for attr in ("mistakes", "wrong_guesses", "errors"):
        val = getattr(game, attr, None)
        if isinstance(val, int):
            return val
    for attr in ("lives", "attempts_left", "remaining_attempts"):
        val = getattr(game, attr, None)
        if isinstance(val, int):
            return max(0, max_attempts - val)
    return 0


def _get_display_word(game: Game) -> str:
    for method_name in ("display_word", "get_masked_word", "masked_word"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            return str(fn())
    word = _get_word(game)
    guessed = _get_guessed_letters(game)
    return " ".join(ch if ch.lower() in guessed or not ch.isalpha() else "_" for ch in word)


def _is_won(game: Game) -> bool:
    fn = getattr(game, "is_won", None)
    if callable(fn):
        return bool(fn())
    word = _get_word(game)
    guessed = _get_guessed_letters(game)
    return bool(word) and all(ch.lower() in guessed for ch in word if ch.isalpha())


def _is_game_over(game: Game, max_attempts: int) -> bool:
    for method_name in ("is_over", "is_game_over"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            return bool(fn())
    mistakes = _get_mistakes(game, max_attempts)
    return _is_won(game) or mistakes >= max_attempts


def _submit_guess(game: Game, letter: str) -> None:
    for method_name in ("guess", "make_guess", "submit_guess", "check_letter"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            fn(letter)
            return
    raise AttributeError("لم يتم العثور على دالة تخمين في Game.")


def _create_game(pack_name: str, words: list, attempts: int, level_info) -> Game:
    attempts_kwargs = (
        {"word": words, "pack": pack_name, "max_attempts": attempts, "level": level_info},
        {"words": words, "max_attempts": attempts, "level": level_info},
        {"pack": pack_name, "attempts": attempts, "level": level_info},
        {"level": level_info, "max_attempts": attempts},
        {"level": level_info},
    )
    for kwargs in attempts_kwargs:
        try:
            return Game(**kwargs)
        except TypeError:
            continue
    return Game()


def _call_hint(game: Game, used_hints: int) -> str:
    for args in ((game, used_hints), (game,), ()):
        try:
            res = get_hint(*args)
            if res:
                return str(res)
        except TypeError:
            continue
    return "لا يوجد تلميح متاح."


def _call_score(game: Game, attempts_left: int, used_hints: int, level_key: str) -> int:
    for args in (
        (game, attempts_left, used_hints),
        (game, used_hints),
        (attempts_left, used_hints, level_key),
        (attempts_left, used_hints),
    ):
        try:
            res = calculate_score(*args)
            if isinstance(res, (int, float)):
                return int(res)
        except TypeError:
            continue
    return max(0, attempts_left * 20 - used_hints * 10)


def play_round(stats: dict) -> None:
    pack_name, words = choose_pack()
    level_key, max_attempts, level_info = choose_level()
    game = _create_game(pack_name, words, max_attempts, level_info)
    used_hints = 0

    while not _is_game_over(game, max_attempts):
        clear_screen()
        mistakes = _get_mistakes(game, max_attempts)
        lives_left = max(0, max_attempts - mistakes)
        guessed = sorted(_get_guessed_letters(game))

        print(f"الباقة: {pack_name} | المستوى: {level_key} | المحاولات المتبقية: {lives_left}/{max_attempts}")
        print(get_stage(mistakes))
        print(f"\nالكلمة: {_get_display_word(game)}")
        if guessed:
            print("الحروف المستخدمة:", ", ".join(guessed))

        letter = read_single_letter()
        if letter == "?":
            used_hints += 1
            print(f"💡 تلميح: {_call_hint(game, used_hints)}")
            input("اضغط Enter للمتابعة...")
            continue

        if letter in guessed:
            print("ℹ️ لقد جرّبت هذا الحرف من قبل.")
            input("اضغط Enter للمتابعة...")
            continue

        _submit_guess(game, letter)

    clear_screen()
    mistakes = _get_mistakes(game, max_attempts)
    lives_left = max(0, max_attempts - mistakes)
    word = _get_word(game)
    stats["games_played"] += 1

    if _is_won(game):
        score = _call_score(game, lives_left, used_hints, level_key)
        stats["wins"] += 1
        stats["total_score"] += score
        print("\n🎉 مبروك! لقد فزت!")
        print(f"الكلمة: {word}")
        print(f"النقاط: {score}")
    else:
        stats["losses"] += 1
        print("\n💀 حظاً أوفر! لقد خسرت.")
        print(f"الكلمة الصحيحة: {word}")


def show_stats(stats: dict) -> None:
    clear_screen()
    print("=== الإحصائيات ===")
    print(f"المباريات: {stats['games_played']}")
    print(f"الفوز: {stats['wins']}")
    print(f"الخسارة: {stats['losses']}")
    print(f"إجمالي النقاط: {stats['total_score']}")
    print("\n=== لوحة الصدارة ===")
    try:
        show_leaderboard()
    except TypeError:
        show_leaderboard(stats)
    input("\nاضغط Enter للعودة للقائمة الرئيسية...")


def ask_play_again() -> bool:
    while True:
        ans = input("\nهل تريد اللعب مرة أخرى؟ (y/n): ").strip().lower()
        if ans in ("y", "yes", "نعم", "ايوة", "أيوة"):
            return True
        if ans in ("n", "no", "لا"):
            return False
        print("⚠️ اكتب y أو n.")


def run() -> None:
    """نقطة الدخول الرئيسية المستدعاة من main.py."""
    stats = {
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "total_score": 0,
    }

    while True:
        clear_screen()
        print("==============================")
        print("      القائمة الرئيسية")
        print("==============================")
        print("1. ابدأ")
        print("2. الإحصائيات")
        print("3. خروج")

        choice = input("اختر رقماً: ").strip()
        if choice == "1":
            while True:
                play_round(stats)
                if not ask_play_again():
                    break
        elif choice == "2":
            show_stats(stats)
        elif choice == "3":
            print("إلى اللقاء!")
            sys.exit(0)
        else:
            print("⚠️ اختيار غير صحيح.")
            input("اضغط Enter للمتابعة...")


if __name__ == "__main__":
    run()import importlib
import os
import sys

from art import get_stage
from game import Game
from hint_manager import get_hint
from levels import get_level, lets_level
from scoring import calculate_score
from show_leaderboard import show_leaderboard

DIFFICULTY_ATTEMPTS = {
    "easy": 8,
    "medium": 6,
    "hard": 4,
}


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def _load_word_loader():
    """إحضار دالة تحميل الباقات/الكلمات من loader أو word_banks دون تضمين كلمات في الكود."""
    candidate_modules = (
        ("loader", ("load_word_banks", "load_packs", "load_words", "get_packs")),
        ("word_banks.loader", ("load_word_banks", "load_packs", "load_words", "get_packs")),
        ("word_banks", ("load_word_banks", "load_packs", "load_words", "get_packs")),
    )
    for mod_name, func_names in candidate_modules:
        try:
            mod = importlib.import_module(mod_name)
        except ImportError:
            continue
        for fn_name in func_names:
            fn = getattr(mod, fn_name, None)
            if callable(fn):
                return fn
    return None


def _normalize_packs(raw_packs) -> dict[str, list]:
    if isinstance(raw_packs, dict):
        return {str(k): list(v) if isinstance(v, (list, tuple, set)) else [v] for k, v in raw_packs.items()}
    if isinstance(raw_packs, (list, tuple)):
        return {str(item): [] for item in raw_packs}
    return {}


def choose_pack() -> tuple[str, list]:
    """اختيار الباقة من المحمّل الخارجي (مجلد json أو word_banks)."""
    loader_fn = _load_word_loader()
    packs: dict[str, list] = {}

    if loader_fn is not None:
        try:
            packs = _normalize_packs(loader_fn())
        except TypeError:
            # بعض المحمّلات تتوقع مسار المجلد
            for folder in ("json", "word_banks"):
                if os.path.isdir(folder):
                    try:
                        packs = _normalize_packs(loader_fn(folder))
                        if packs:
                            break
                    except Exception:
                        continue

    if not packs:
        raise RuntimeError(
            "تعذر تحميل الباقات من loader / word_banks. تأكد من وجود دالة التحميل في الريبو."
        )

    names = list(packs.keys())
    print("\n=== اختيار الباقة ===")
    for idx, name in enumerate(names, start=1):
        print(f"{idx}. {name}")

    while True:
        choice = input("اختر رقم الباقة: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(names):
                selected = names[idx]
                return selected, packs[selected]
        print("⚠️ اختيار غير صحيح، جرّب مرة أخرى.")


def _normalize_level_key(value) -> str:
    if isinstance(value, dict):
        for key in ("name", "level", "difficulty"):
            if key in value:
                value = value[key]
                break
    text = str(value).strip().lower()
    aliases = {
        "1": "easy",
        "easy": "easy",
        "سهل": "easy",
        "2": "medium",
        "medium": "medium",
        "متوسط": "medium",
        "3": "hard",
        "hard": "hard",
        "صعب": "hard",
    }
    return aliases.get(text, "medium")


def choose_level() -> tuple[str, int, object]:
    """اختيار المستوى وضبط المحاولات: سهل 8، متوسط 6، صعب 4."""
    print("\n=== اختيار المستوى ===")
    level_info = None

    try:
        picked = lets_level()
        if picked is not None:
            level_info = get_level(picked) if callable(get_level) else picked
    except TypeError:
        level_info = None

    if level_info is None:
        print("1. سهل (8 محاولات)\n2. متوسط (6 محاولات)\n3. صعب (4 محاولات)")
        mapping = {"1": "easy", "2": "medium", "3": "hard"}
        while True:
            choice = input("اختر رقم المستوى: ").strip()
            if choice in mapping:
                key = mapping[choice]
                level_info = get_level(key) if callable(get_level) else key
                break
            print("⚠️ اختيار غير صحيح، جرّب مرة أخرى.")

    level_key = _normalize_level_key(level_info)
    attempts = DIFFICULTY_ATTEMPTS[level_key]
    return level_key, attempts, level_info


def read_single_letter(prompt: str = "أدخل حرفاً واحداً (أو '?' للتلميح): ") -> str:
    """التحقق من أن الإدخال حرف واحد فقط بدون أرقام أو رموز (مع السماح بـ ? للتلميح)."""
    while True:
        raw = input(prompt).strip()
        if raw == "?":
            return "?"
        if len(raw) != 1 or raw.isdigit() or not raw.isalpha():
            print("⚠️ أدخل حرفاً واحداً فقط بدون أرقام أو رموز.")
            continue
        return raw.lower()


def _get_guessed_letters(game: Game) -> set[str]:
    for attr in ("guessed_letters", "guesses", "used_letters"):
        val = getattr(game, attr, None)
        if isinstance(val, (set, list, tuple)):
            return {str(ch).lower() for ch in val}
    return set()


def _get_word(game: Game) -> str:
    for attr in ("word", "secret_word", "target_word"):
        val = getattr(game, attr, None)
        if isinstance(val, str) and val:
            return val
    return ""


def _get_mistakes(game: Game, max_attempts: int) -> int:
    for attr in ("mistakes", "wrong_guesses", "errors"):
        val = getattr(game, attr, None)
        if isinstance(val, int):
            return val
    for attr in ("lives", "attempts_left", "remaining_attempts"):
        val = getattr(game, attr, None)
        if isinstance(val, int):
            return max(0, max_attempts - val)
    return 0


def _get_display_word(game: Game) -> str:
    for method_name in ("display_word", "get_masked_word", "masked_word"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            return str(fn())
    word = _get_word(game)
    guessed = _get_guessed_letters(game)
    return " ".join(ch if ch.lower() in guessed or not ch.isalpha() else "_" for ch in word)


def _is_won(game: Game) -> bool:
    fn = getattr(game, "is_won", None)
    if callable(fn):
        return bool(fn())
    word = _get_word(game)
    guessed = _get_guessed_letters(game)
    return bool(word) and all(ch.lower() in guessed for ch in word if ch.isalpha())


def _is_game_over(game: Game, max_attempts: int) -> bool:
    for method_name in ("is_over", "is_game_over"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            return bool(fn())
    mistakes = _get_mistakes(game, max_attempts)
    return _is_won(game) or mistakes >= max_attempts


def _submit_guess(game: Game, letter: str) -> None:
    for method_name in ("guess", "make_guess", "submit_guess", "check_letter"):
        fn = getattr(game, method_name, None)
        if callable(fn):
            fn(letter)
            return
    raise AttributeError("لم يتم العثور على دالة تخمين في Game.")


def _create_game(pack_name: str, words: list, attempts: int, level_info) -> Game:
    attempts_kwargs = (
        {"word": words, "pack": pack_name, "max_attempts": attempts, "level": level_info},
        {"words": words, "max_attempts": attempts, "level": level_info},
        {"pack": pack_name, "attempts": attempts, "level": level_info},
        {"level": level_info, "max_attempts": attempts},
        {"level": level_info},
    )
    for kwargs in attempts_kwargs:
        try:
            return Game(**kwargs)
        except TypeError:
            continue
    return Game()


def _call_hint(game: Game, used_hints: int) -> str:
    for args in ((game, used_hints), (game,), ()):
        try:
            res = get_hint(*args)
            if res:
                return str(res)
        except TypeError:
            continue
    return "لا يوجد تلميح متاح."


def _call_score(game: Game, attempts_left: int, used_hints: int, level_key: str) -> int:
    for args in (
        (game, attempts_left, used_hints),
        (game, used_hints),
        (attempts_left, used_hints, level_key),
        (attempts_left, used_hints),
    ):
        try:
            res = calculate_score(*args)
            if isinstance(res, (int, float)):
                return int(res)
        except TypeError:
            continue
    return max(0, attempts_left * 20 - used_hints * 10)


def play_round(stats: dict) -> None:
    pack_name, words = choose_pack()
    level_key, max_attempts, level_info = choose_level()
    game = _create_game(pack_name, words, max_attempts, level_info)
    used_hints = 0

    while not _is_game_over(game, max_attempts):
        clear_screen()
        mistakes = _get_mistakes(game, max_attempts)
        lives_left = max(0, max_attempts - mistakes)
        guessed = sorted(_get_guessed_letters(game))

        print(f"الباقة: {pack_name} | المستوى: {level_key} | المحاولات المتبقية: {lives_left}/{max_attempts}")
        print(get_stage(mistakes))
        print(f"\nالكلمة: {_get_display_word(game)}")
        if guessed:
            print("الحروف المستخدمة:", ", ".join(guessed))

        letter = read_single_letter()
        if letter == "?":
            used_hints += 1
            print(f"💡 تلميح: {_call_hint(game, used_hints)}")
            input("اضغط Enter للمتابعة...")
            continue

        if letter in guessed:
            print("ℹ️ لقد جرّبت هذا الحرف من قبل.")
            input("اضغط Enter للمتابعة...")
            continue

        _submit_guess(game, letter)

    clear_screen()
    mistakes = _get_mistakes(game, max_attempts)
    lives_left = max(0, max_attempts - mistakes)
    word = _get_word(game)
    stats["games_played"] += 1

    if _is_won(game):
        score = _call_score(game, lives_left, used_hints, level_key)
        stats["wins"] += 1
        stats["total_score"] += score
        print("\n🎉 مبروك! لقد فزت!")
        print(f"الكلمة: {word}")
        print(f"النقاط: {score}")
    else:
        stats["losses"] += 1
        print("\n💀 حظاً أوفر! لقد خسرت.")
        print(f"الكلمة الصحيحة: {word}")


def show_stats(stats: dict) -> None:
    clear_screen()
    print("=== الإحصائيات ===")
    print(f"المباريات: {stats['games_played']}")
    print(f"الفوز: {stats['wins']}")
    print(f"الخسارة: {stats['losses']}")
    print(f"إجمالي النقاط: {stats['total_score']}")
    print("\n=== لوحة الصدارة ===")
    try:
        show_leaderboard()
    except TypeError:
        show_leaderboard(stats)
    input("\nاضغط Enter للعودة للقائمة الرئيسية...")


def ask_play_again() -> bool:
    while True:
        ans = input("\nهل تريد اللعب مرة أخرى؟ (y/n): ").strip().lower()
        if ans in ("y", "yes", "نعم", "ايوة", "أيوة"):
            return True
        if ans in ("n", "no", "لا"):
            return False
        print("⚠️ اكتب y أو n.")


def run() -> None:
    """نقطة الدخول الرئيسية المستدعاة من main.py."""
    stats = {
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "total_score": 0,
    }

    while True:
        clear_screen()
        print("==============================")
        print("      القائمة الرئيسية")
        print("==============================")
        print("1. ابدأ")
        print("2. الإحصائيات")
        print("3. خروج")

        choice = input("اختر رقماً: ").strip()
        if choice == "1":
            while True:
                play_round(stats)
                if not ask_play_again():
                    break
        elif choice == "2":
            show_stats(stats)
        elif choice == "3":
            print("إلى اللقاء!")
            sys.exit(0)
        else:
            print("⚠️ اختيار غير صحيح.")
            input("اضغط Enter للمتابعة...")


if __name__ == "__main__":
    run()
