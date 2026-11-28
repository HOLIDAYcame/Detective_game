import os
import json
import random

# ==========================================
# НАСТРОЙКИ ПАРОЛЕЙ ДЛЯ ТЕКСТОВЫХ ШИФРОВ
# ==========================================
SECRETS_TEXT = {
    "sga_minecraft": "PORTAL KAZAN",
    "periodic_word": "CARBON",          # Лучше слова, раскладывающиеся на элементы (C-Ar-B-O-N)
    "scytale_secret": "SPARTA_KEY_21",
    "scytale_diameter": 4,              # Кол-во символов на один оборот
    "zalgo_secret": "The password was kept by your friend",
    "keyboard_ru_secret": "Привет, ключ внутри архива",
    "qwerty_coords_word": "KAZAN",
    "case_binary_secret": "OK",         # Короткое ASCII-слово (8 бит на букву = 8 букв текста-прикрытия)
    "case_binary_cover": "Обычное сообщение без всякого подвоха",
    "survivor_bias_word": "EXIT",       # 4 строки по 25 букв (в каждой не хватает 1 буквы слова)
    "book_cipher_secret": "КЛЮЧ",
    "book_text": (
        "Ночной ветер качал старые фонари над пустой улицей. "
        "Казалось, что весь город уснул, но в окне на четвертом этаже еще горел свет. "
        "Люди редко замечают детали, когда спешат домой. "
        "Часы на башне пробили полночь, и тишина стала абсолютной."
    ),
    "what3words_placeholder": "///слово.слово.слово (вставь реальные 3 слова точки в Казани с what3words.com)",
}

BASE_DIR = "arg_assets/text"
os.makedirs(BASE_DIR, exist_ok=True)


# 1. Галактический алфавит Minecraft (SGA в Unicode)
SGA_MAP = {
    'A': 'ᔑ', 'B': 'ʖ', 'C': 'ᓵ', 'D': '↸', 'E': 'ᒷ', 'F': '⎓', 'G': '⊣',
    'H': '⍑', 'I': '╎', 'J': '⋮', 'K': 'ꖌ', 'L': 'ꖎ', 'M': 'ᒲ', 'N': 'リ',
    'O': '𝙹', 'P': '!¡', 'Q': 'ᑑ', 'R': '∷', 'S': 'ᓭ', 'T': 'ℸ ̣', 'U': '⚍',
    'V': '⍊', 'W': '∴', 'X': '̇/', 'Y': '||', 'Z': '⨅', ' ': '   '
}

def gen_minecraft_sga(text):
    return "".join(SGA_MAP.get(ch, ch) for ch in text.upper())


# 2. Таблица Менделеева (атомные номера)
ELEMENTS = {
    "H": 1, "HE": 2, "LI": 3, "BE": 4, "B": 5, "C": 6, "N": 7, "O": 8, "F": 9, "NE": 10,
    "NA": 11, "MG": 12, "AL": 13, "SI": 14, "P": 15, "S": 16, "CL": 17, "AR": 18, "K": 19, "CA": 20,
    "SC": 21, "TI": 22, "V": 23, "CR": 24, "MN": 25, "FE": 26, "CO": 27, "NI": 28, "CU": 29, "ZN": 30,
    "GA": 31, "GE": 32, "AS": 33, "SE": 34, "BR": 35, "KR": 36, "RB": 37, "SR": 38, "Y": 39, "ZR": 40,
    "NB": 41, "MO": 42, "TC": 43, "RU": 44, "RH": 45, "PD": 46, "AG": 47, "CD": 48, "IN": 49, "SN": 50,
    "SB": 51, "TE": 52, "I": 53, "XE": 54, "CS": 55, "BA": 56, "LA": 57, "CE": 58, "PR": 59, "ND": 60,
    "PM": 61, "SM": 62, "EU": 63, "GD": 64, "TB": 65, "DY": 66, "HO": 67, "ER": 68, "TM": 69, "YB": 70,
    "LU": 71, "HF": 72, "TA": 73, "W": 74, "RE": 75, "OS": 76, "IR": 77, "PT": 78, "AU": 79, "HG": 80,
    "TL": 81, "PB": 82, "BI": 83, "PO": 84, "AT": 85, "RN": 86, "FR": 87, "RA": 88, "AC": 89, "TH": 90,
    "PA": 91, "U": 92, "NP": 93, "PU": 94, "AM": 95, "CM": 96, "BK": 97, "CF": 98, "ES": 99, "FM": 100
}

def gen_periodic_numbers(word):
    w = word.upper()
    nums, i = [], 0
    while i < len(w):
        if i + 2 <= len(w) and w[i:i+2] in ELEMENTS:
            nums.append(str(ELEMENTS[w[i:i+2]]))
            i += 2
        elif w[i] in ELEMENTS:
            nums.append(str(ELEMENTS[w[i]]))
            i += 1
        else:
            nums.append(f"[{w[i]}?]")
            i += 1
    return " - ".join(nums)


# 3. Шифр Скитала (транспозиция)
def gen_scytale(text, diameter=4):
    clean = text.replace(" ", "_")
    while len(clean) % diameter != 0:
        clean += "X"
    cols = len(clean) // diameter
    result = []
    for c in range(cols):
        for r in range(diameter):
            result.append(clean[r * cols + c])
    return "".join(result)


# 4. Zalgo-текст
def gen_zalgo(text, intensity=5):
    rng = random.Random(42)
    marks = [chr(c) for c in range(0x0300, 0x036F)]
    out = []
    for ch in text:
        out.append(ch)
        if ch != " ":
            out.extend(rng.choices(marks, k=intensity))
    return "".join(out)


# 5. Клавиатурный сдвиг (Русская раскладка -> Английские клавиши)
RU_EN = dict(zip(
    "йцукенгшщзхъфывапролджэячсмитьбю.ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,",
    "qwertyuiop[]asdfghjkl;'zxcvbnm,./QWERTYUIOP{}ASDFGHJKL:\"ZXCVBNM<>?"
))

def gen_keyboard_layout(text):
    return "".join(RU_EN.get(ch, ch) for ch in text)


# 6. Координаты клавиатуры QWERTY (ряд-колонка)
QWERTY_ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]

def gen_qwerty_coords(word):
    coords = []
    for ch in word.upper():
        for r_idx, row in enumerate(QWERTY_ROWS, start=1):
            if ch in row:
                coords.append(f"{r_idx}-{row.index(ch) + 1}")
                break
    return " ".join(coords)


# 7. Двоичный код через регистр букв (Заглавная = 1, Строчная = 0)
def gen_case_binary(secret_ascii, cover_text):
    bits = "".join(f"{ord(c):08b}" for c in secret_ascii)
    out, b_idx = [], 0
    for ch in cover_text:
        if ch.isalpha() and b_idx < len(bits):
            out.append(ch.upper() if bits[b_idx] == "1" else ch.lower())
            b_idx += 1
        else:
            out.append(ch.lower())
    return "".join(out)


# 8. Ошибка выжившего (25 букв из 26, пропавшая буква = часть пароля)
def gen_survivor_bias(word):
    rng = random.Random(99)
    alphabet = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    lines = []
    for ch in word.upper():
        subset = [c for c in alphabet if c != ch]
        rng.shuffle(subset)
        lines.append(" ".join(subset))
    return "\n".join(lines)


# 9. Шифр по книге (индекс_слова:индекс_буквы)
def gen_book_cipher(secret, book_text):
    words = [w.strip(".,!?;:\"'") for w in book_text.split()]
    rng = random.Random(13)
    codes = []
    for ch in secret.lower():
        matches = []
        for w_i, w in enumerate(words, start=1):
            for c_i, c in enumerate(w.lower(), start=1):
                if c == ch:
                    matches.append(f"{w_i}:{c_i}")
        codes.append(rng.choice(matches) if matches else f"[{ch}?]")
    return "  ".join(codes)


if __name__ == "__main__":
    data = {
        "minecraft_sga": {
            "secret": SECRETS_TEXT["sga_minecraft"],
            "encoded": gen_minecraft_sga(SECRETS_TEXT["sga_minecraft"])
        },
        "periodic_table": {
            "secret": SECRETS_TEXT["periodic_word"],
            "encoded": gen_periodic_numbers(SECRETS_TEXT["periodic_word"])
        },
        "scytale": {
            "secret": SECRETS_TEXT["scytale_secret"],
            "diameter": SECRETS_TEXT["scytale_diameter"],
            "encoded": gen_scytale(SECRETS_TEXT["scytale_secret"], SECRETS_TEXT["scytale_diameter"])
        },
        "zalgo": {
            "secret": SECRETS_TEXT["zalgo_secret"],
            "encoded": gen_zalgo(SECRETS_TEXT["zalgo_secret"])
        },
        "keyboard_layout": {
            "secret": SECRETS_TEXT["keyboard_ru_secret"],
            "encoded": gen_keyboard_layout(SECRETS_TEXT["keyboard_ru_secret"])
        },
        "qwerty_coords": {
            "secret": SECRETS_TEXT["qwerty_coords_word"],
            "encoded": gen_qwerty_coords(SECRETS_TEXT["qwerty_coords_word"])
        },
        "case_binary": {
            "secret": SECRETS_TEXT["case_binary_secret"],
            "encoded": gen_case_binary(SECRETS_TEXT["case_binary_secret"], SECRETS_TEXT["case_binary_cover"])
        },
        "survivor_bias": {
            "secret": SECRETS_TEXT["survivor_bias_word"],
            "encoded": gen_survivor_bias(SECRETS_TEXT["survivor_bias_word"])
        },
        "book_cipher": {
            "secret": SECRETS_TEXT["book_cipher_secret"],
            "book_text": SECRETS_TEXT["book_text"],
            "encoded": gen_book_cipher(SECRETS_TEXT["book_cipher_secret"], SECRETS_TEXT["book_text"])
        },
        "phonetic_latin_example": {
            "secret": "Ключ под столом",
            "encoded": "Klyuch pod stolom -> Cluchius podus stolum (читается вслух по звучанию)"
        },
        "what3words": {
            "encoded": SECRETS_TEXT["what3words_placeholder"]
        }
    }

    # Сохраняем JSON для сайта
    with open(f"{BASE_DIR}/ciphers_data.json", "w", encoding="utf-8") as jf:
        json.dump(data, jf, ensure_ascii=False, indent=2)

    # Сохраняем читаемый TXT
    with open(f"{BASE_DIR}/all_text_ciphers.txt", "w", encoding="utf-8") as tf:
        for name, item in data.items():
            tf.write(f"=== {name.upper()} ===\n")
            if "secret" in item:
                tf.write(f"Ответ: {item['secret']}\n")
            if "diameter" in item:
                tf.write(f"Диаметр цилиндра: {item['diameter']}\n")
            if "book_text" in item:
                tf.write(f"Текст-ключ: {item['book_text']}\n")
            tf.write(f"Шифр:\n{item['encoded']}\n\n")

    print("Готово! Текстовые шифры сохранены в ./arg_assets/text/")