import os
import zipfile
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import map_coordinates
from PIL import Image, ImageDraw, ImageFont
import qrcode
import piexif
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

# ==========================================
# НАСТРОЙКИ ПАРОЛЕЙ И СЕКРЕТОВ
# ==========================================
SECRETS = {
    "black_on_black": "SHADOW_KEY_01",
    "zoom_microtext": "MICRO_CODE_8000",
    "polar_text": "POLAR_VORTEX",
    "damaged_qr": "https://example.com/secret-stage",
    "exif_comment": "PASSWORD_IN_EXIF_42",
    "zip_polyglot_text": "Ты нашел скрытый архив! Ключ: POLYGLOT_77",
    "file_sizes_word": "HELP",  # Создаст 4 файла с размерами 72, 69, 76, 80 байт
    "pdf_censored": "СЕКРЕТНЫЙ ПАРОЛЬ: ARCHIVE_2026",
    "ultrasound_morse": "SOS",
    "spectrogram_text": "SIGNAL 404",
    "piano_notes": "CAGEBAD",  # Только буквы A-G
    "zero_width_cover": "Привет, как дела? Встречаемся завтра.",
    "zero_width_secret": "GHOST",
    "hex_palette_word": "HELLO!",  # Длина кратна 3 для RGB-цветов
}

BASE_DIR = "arg_assets"
for sub in ["images", "audio", "files", "text"]:
    os.makedirs(os.path.join(BASE_DIR, sub), exist_ok=True)


def get_font(size=40):
    """Пытается загрузить стандартный шрифт Windows, иначе берет дефолтный."""
    for font_name in ["arial.ttf", "consola.ttf", "DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default()


# ==========================================
# 1. ВИЗУАЛЬНЫЕ ЗАГАДКИ
# ==========================================

def gen_black_on_black(text):
    """Текст цветом #010101 на черном фоне #000000."""
    img = Image.new("RGB", (800, 300), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((100, 120), text, fill=(1, 1, 1), font=get_font(60))
    img.save(f"{BASE_DIR}/images/01_black_on_black.png")


def gen_zoom_puzzle(text):
    """Картинка 8000x8000 с микротекстом в правом нижнем углу."""
    img = Image.new("RGB", (8000, 8000), (15, 15, 18))
    draw = ImageDraw.Draw(img)
    # Рисуем отвлекающий шум/сетку в центре
    for i in range(0, 8000, 400):
        draw.line([(i, 0), (i, 8000)], fill=(20, 20, 25), width=2)
        draw.line([(0, i), (8000, i)], fill=(20, 20, 25), width=2)
    # Микротекст в координатах (7820, 7950)
    draw.text((7820, 7950), text, fill=(180, 180, 180), font=get_font(12))
    img.save(f"{BASE_DIR}/images/02_zoom_8000x8000.png")


def gen_polar_anamorphosis(text):
    """Сворачивает текст в круг (Rectangular to Polar)."""
    size = 600
    src = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(src)
    # Текст в верхней трети (после разворота станет кольцом)
    draw.text((40, 150), text, fill=255, font=get_font(72))
    src_arr = np.array(src, dtype=np.float32)

    y, x = np.indices((size, size))
    cx, cy = size / 2.0, size / 2.0
    dx, dy = x - cx, y - cy
    r = np.sqrt(dx**2 + dy**2)
    theta = np.arctan2(dy, dx)  # от -pi до pi

    # Маппинг полярных координат обратно в прямоугольные
    map_x = ((theta + np.pi) / (2 * np.pi)) * (size - 1)
    map_y = (r / (size / 2.0)) * (size - 1)

    polar_arr = map_coordinates(src_arr, [map_y, map_x], order=1, mode="constant", cval=0)
    Image.fromarray(polar_arr.astype(np.uint8)).save(f"{BASE_DIR}/images/03_polar_vortex.png")


def gen_damaged_qr(data):
    """QR-код с уровнем коррекции H (30%) и замазанным центром."""
    qr = qrcode.QRCode(
        version=4,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size
    # Замазываем ~20% площади (игрокам придется дорисовать или восстановить)
    draw.rectangle([w * 0.35, h * 0.35, w * 0.65, h * 0.65], fill=(120, 120, 120))
    img.save(f"{BASE_DIR}/images/04_damaged_qr.png")


# ==========================================
# 2. ФАЙЛЫ И МЕТАДАННЫЕ
# ==========================================

def gen_exif_photo(comment):
    """Обычное фото с подсказкой в EXIF (UserComment / Artist)."""
    img = Image.new("RGB", (600, 400), (30, 35, 45))
    draw = ImageDraw.Draw(img)
    draw.text((150, 180), "Nothing to see here", fill=(200, 200, 200), font=get_font(32))
    exif_dict = {
        "0th": {piexif.ImageIFD.Artist: comment.encode("utf-8")},
        "Exif": {piexif.ExifIFD.UserComment: b"ASCII\x00\x00\x00" + comment.encode("utf-8")},
    }
    exif_bytes = piexif.dump(exif_dict)
    img.save(f"{BASE_DIR}/files/01_exif_clue.jpg", exif=exif_bytes)


def gen_jpg_zip_polyglot(secret_text):
    """Аналог copy /b image.jpg + secret.zip result.jpg."""
    jpg_path = f"{BASE_DIR}/files/_temp.jpg"
    zip_path = f"{BASE_DIR}/files/_temp.zip"
    out_path = f"{BASE_DIR}/files/02_polyglot_photo.jpg"

    img = Image.new("RGB", (500, 300), (20, 40, 30))
    draw = ImageDraw.Draw(img)
    draw.text((80, 130), "Just a normal JPG", fill=(220, 220, 220), font=get_font(36))
    img.save(jpg_path)

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("secret.txt", secret_text)

    with open(jpg_path, "rb") as f1, open(zip_path, "rb") as f2, open(out_path, "wb") as out:
        out.write(f1.read() + f2.read())

    os.remove(jpg_path)
    os.remove(zip_path)


def gen_byte_size_files(word):
    """Создает 1.txt, 2.txt... где размер файла в байтах = ASCII-код буквы."""
    folder = f"{BASE_DIR}/files/03_byte_sizes"
    os.makedirs(folder, exist_ok=True)
    for idx, ch in enumerate(word, start=1):
        with open(f"{folder}/{idx}.txt", "wb") as f:
            f.write(b" " * ord(ch))


def gen_censored_pdf(secret_text):
    """PDF с черной плашкой поверх текста, который можно выделить и скопировать."""
    c = canvas.Canvas(f"{BASE_DIR}/files/04_classified.pdf", pagesize=A4)
    c.setFont("Helvetica", 14)
    c.drawString(72, 750, "TOP SECRET ARCHIVE // CASE #2111")
    c.drawString(72, 710, "Access credentials:")
    # Пишем секрет
    c.setFillColorRGB(0, 0, 0)
    c.drawString(72, 680, secret_text)
    # Накладываем черный прямоугольник прямо поверх
    c.rect(68, 673, 350, 22, fill=1, stroke=0)
    c.save()


# ==========================================
# 3. АУДИО-ЗАГАДКИ (.WAV БЕЗ СЖАТИЯ)
# ==========================================

MORSE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..', ' ': '/'
}


def gen_ultrasound_morse(text, freq=17000, sr=44100):
    """Ультразвук 17 кГц (азбука Морзе) + тихий фоновый шум."""
    unit = int(0.12 * sr)
    signal = []
    for ch in text.upper():
        code = MORSE.get(ch, '')
        for sym in code:
            dur = unit if sym == '.' else unit * 3
            t = np.linspace(0, dur / sr, dur, endpoint=False)
            signal.append(0.5 * np.sin(2 * np.pi * freq * t))
            signal.append(np.zeros(unit))
        signal.append(np.zeros(unit * 2))

    ultra = np.concatenate(signal)
    # Добавляем легкий низкочастотный гул (120 Гц), чтобы файл не казался пустым
    t_all = np.linspace(0, len(ultra) / sr, len(ultra), endpoint=False)
    hum = 0.08 * np.sin(2 * np.pi * 120 * t_all)
    audio = np.int16(np.clip(ultra + hum, -1, 1) * 32767)
    wavfile.write(f"{BASE_DIR}/audio/01_ultrasound_morse.wav", sr, audio)


def gen_spectrogram_audio(text, sr=44100, duration=4.0):
    """Вшивает текст в спектрограмму аудио (от 1500 Гц до 11000 Гц)."""
    w, h = 250, 80
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)
    draw.text((10, 20), text, fill=255, font=get_font(34))
    arr = np.flipud(np.array(img, dtype=np.float32) / 255.0)

    n_samples = int(sr * duration)
    audio = np.zeros(n_samples, dtype=np.float32)
    freqs = np.linspace(1500, 11000, h)
    t = np.linspace(0, duration, n_samples, endpoint=False)

    # Растягиваем амплитудную огибающую каждой частоты по времени
    x_old = np.linspace(0, 1, w)
    x_new = np.linspace(0, 1, n_samples)

    for row in range(h):
        if np.max(arr[row]) > 0.05:
            env = np.interp(x_new, x_old, arr[row])
            phase = np.random.uniform(0, 2 * np.pi)
            audio += env * np.sin(2 * np.pi * freqs[row] * t + phase)

    audio /= (np.max(np.abs(audio)) + 1e-6)
    wavfile.write(f"{BASE_DIR}/audio/02_spectrogram.wav", sr, np.int16(audio * 28000))


def gen_piano_melody(notes_str, sr=44100):
    """Генерирует мелодию, где ноты C, D, E, F, G, A, B соответствуют буквам."""
    note_freqs = {
        'C': 261.63, 'D': 293.66, 'E': 329.63, 'F': 349.23,
        'G': 392.00, 'A': 440.00, 'B': 493.88
    }
    dur = 0.55
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    envelope = np.exp(-4.0 * t)  # Затухание как у пианино
    chunks = []
    for ch in notes_str.upper():
        f = note_freqs.get(ch, 0)
        if f > 0:
            wave = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * envelope
            chunks.append(wave)
    audio = np.concatenate(chunks)
    audio /= np.max(np.abs(audio))
    wavfile.write(f"{BASE_DIR}/audio/03_piano_code.wav", sr, np.int16(audio * 30000))


# ==========================================
# 4. ТЕКСТОВАЯ СТЕГАНОГРАФИЯ И ШИФРЫ
# ==========================================

def gen_text_puzzles():
    """Генерирует Zero-Width текст и Hex-палитру (ASCII -> HEX)."""
    # 1. Zero-Width Steganography (U+200B = 0, U+200C = 1)
    bits = ''.join(f'{ord(c):08b}' for c in SECRETS["zero_width_secret"])
    hidden = ''.join('\u200b' if b == '0' else '\u200c' for b in bits)
    cover = SECRETS["zero_width_cover"]
    zw_result = cover[:5] + hidden + cover[5:]

    # 2. Hex-палитра из ASCII
    hex_str = SECRETS["hex_palette_word"].encode("ascii").hex().upper()
    colors = ["#" + hex_str[i:i+6].ljust(6, "0") for i in range(0, len(hex_str), 6)]

    with open(f"{BASE_DIR}/text/generated_texts.txt", "w", encoding="utf-8") as f:
        f.write("=== 1. ZERO-WIDTH STEGANOGRAPHY ===\n")
        f.write(zw_result + "\n\n")
        f.write("=== 2. HEX PALETTE (ASCII) ===\n")
        f.write(" ".join(colors) + "\n")


if __name__ == "__main__":
    print("Генерация ARG-ассетов...")
    gen_black_on_black(SECRETS["black_on_black"])
    gen_zoom_puzzle(SECRETS["zoom_microtext"])
    gen_polar_anamorphosis(SECRETS["polar_text"])
    gen_damaged_qr(SECRETS["damaged_qr"])
    gen_exif_photo(SECRETS["exif_comment"])
    gen_jpg_zip_polyglot(SECRETS["zip_polyglot_text"])
    gen_byte_size_files(SECRETS["file_sizes_word"])
    gen_censored_pdf(SECRETS["pdf_censored"])
    gen_ultrasound_morse(SECRETS["ultrasound_morse"])
    gen_spectrogram_audio(SECRETS["spectrogram_text"])
    gen_piano_melody(SECRETS["piano_notes"])
    gen_text_puzzles()
    print(f"Готово! Все файлы сохранены в папку ./{BASE_DIR}/")