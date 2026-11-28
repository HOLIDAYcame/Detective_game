import os
import subprocess
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
from pysstv.color import MartinM1

# ==========================================
# НАСТРОЙКИ ПАРОЛЕЙ ДЛЯ ВТОРОЙ ЧАСТИ
# ==========================================
SECRETS_PART2 = {
    "sstv_text": "CODE: MOON_1969",
    "braille_word": "STARS",          # Только латиница A-Z
    "stereogram_text": "3D_KEY",      # Короткое слово (до 6-7 символов)
    "frame25_secret": "PASS: FRAME_25_OK",
    "mkv_hidden_sub": "СЕКРЕТНЫЙ КЛЮЧ В СУБТИТРАХ: MKV_GHOST",
    "stereo_whisper_text": "KEY IS NINE FOUR TWO",
}

BASE_DIR = "arg_assets"
for sub in ["images", "audio", "files", "video"]:
    os.makedirs(os.path.join(BASE_DIR, sub), exist_ok=True)


def get_font(size=40):
    for font_name in ["arialbd.ttf", "arial.ttf", "consola.ttf"]:
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default()


# ==========================================
# 1. SSTV (картинка -> модемный аудиосигнал)
# ==========================================
def gen_sstv(text):
    """Генерирует SSTV-сигнал (Martin M1, 320x256) в формате WAV."""
    img = Image.new("RGB", (320, 256), (10, 15, 30))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 310, 246], outline=(0, 255, 180), width=3)
    draw.text((25, 60), "SSTV TRANSMISSION", fill=(0, 255, 180), font=get_font(22))
    draw.text((25, 130), text, fill=(255, 255, 255), font=get_font(28))

    sstv = MartinM1(img, samples_per_sec=44100, bits=16)
    sstv.write_wav(f"{BASE_DIR}/audio/04_sstv_signal.wav")


# ==========================================
# 2. ШРИФТ БРАЙЛЯ КАК ЗВЕЗДНОЕ НЕБО
# ==========================================
BRAILLE_MAP = {
    'A': [1], 'B': [1, 2], 'C': [1, 4], 'D': [1, 4, 5], 'E': [1, 5],
    'F': [1, 2, 4], 'G': [1, 2, 4, 5], 'H': [1, 2, 5], 'I': [2, 4], 'J': [2, 4, 5],
    'K': [1, 3], 'L': [1, 2, 3], 'M': [1, 3, 4], 'N': [1, 3, 4, 5], 'O': [1, 3, 5],
    'P': [1, 2, 3, 4], 'Q': [1, 2, 3, 4, 5], 'R': [1, 2, 3, 5], 'S': [2, 3, 4],
    'T': [2, 3, 4, 5], 'U': [1, 3, 6], 'V': [1, 2, 3, 6], 'W': [2, 4, 5, 6],
    'X': [1, 3, 4, 6], 'Y': [1, 3, 4, 5, 6], 'Z': [1, 3, 5, 6]
}

def gen_braille_sky(word):
    """Рисует ночное небо, где созвездие в центре — это слово шрифтом Брайля."""
    w, h = 1200, 700
    img = Image.new("RGB", (w, h), (5, 8, 18))
    draw = ImageDraw.Draw(img)

    # Фоновые случайные тусклые звезды
    rng = np.random.default_rng(42)
    for _ in range(350):
        sx, sy = rng.integers(0, w), rng.integers(0, h)
        r = rng.choice([1, 1, 2])
        brightness = rng.integers(60, 140)
        draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(brightness, brightness, brightness+20))

    # Сетка Брайля в центре (каждый символ: 2 колонки x 3 ряда)
    # Нумерация точек Брайля: 1,2,3 (левый столбец сверху вниз), 4,5,6 (правый)
    offsets = {
        1: (0, 0), 2: (0, 35), 3: (0, 70),
        4: (35, 0), 5: (35, 35), 6: (35, 70)
    }
    start_x = (w - len(word) * 110) // 2
    start_y = h // 2 - 40

    for idx, ch in enumerate(word.upper()):
        dots = BRAILLE_MAP.get(ch, [])
        bx = start_x + idx * 110
        for d in dots:
            dx, dy = offsets[d]
            px, py = bx + dx, start_y + dy
            # Яркая звезда с ореолом
            draw.ellipse([px-6, py-6, px+6, py+6], fill=(60, 90, 160))
            draw.ellipse([px-3, py-3, px+3, py+3], fill=(240, 248, 255))

    img.save(f"{BASE_DIR}/images/05_braille_stars.png")


# ==========================================
# 3. СТЕРЕОГРАММА («ВОЛШЕБНЫЙ ГЛАЗ»)
# ==========================================
def gen_stereogram(text):
    """Генерирует автостереограмму (SIRDS) со скрытым 3D-текстом."""
    w, h = 900, 450
    strip_w = 110

    # 1. Создаем карту глубины (Depth Map)
    depth_img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(depth_img)
    draw.text((140, 140), text, fill=255, font=get_font(130))
    depth = np.array(depth_img, dtype=np.float32) / 255.0

    # 2. Генерируем случайный цветной паттерн (полосу)
    rng = np.random.default_rng(101)
    pattern = rng.integers(0, 256, size=(h, strip_w, 3), dtype=np.uint8)
    out = np.zeros((h, w, 3), dtype=np.uint8)

    # 3. Алгоритм сдвига пикселей по карте глубины
    max_shift = 22
    for y in range(h):
        for x in range(w):
            if x < strip_w:
                out[y, x] = pattern[y, x]
            else:
                shift = int(depth[y, x] * max_shift)
                out[y, x] = out[y, x - strip_w + shift]

    Image.fromarray(out).save(f"{BASE_DIR}/images/06_stereogram.png")


# ==========================================
# 4. СТЕРЕО-АУДИО С РЕВЕРСОМ (ЛЕВО / ПРАВО)
# ==========================================
def gen_stereo_reverse(secret_phrase, sr=44100):
    """Левый канал: обычный тон/помехи. Правый канал: тихий реверс-голос."""
    try:
        from gtts import gTTS
        mp3_tmp = f"{BASE_DIR}/audio/_tts_tmp.mp3"
        wav_tmp = f"{BASE_DIR}/audio/_tts_tmp.wav"
        gTTS(text=secret_phrase, lang="en").save(mp3_tmp)
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_tmp, "-ar", str(sr), "-ac", "1", wav_tmp],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
        )
        _, voice = wavfile.read(wav_tmp)
        voice = voice.astype(np.float32) / 32768.0
        # Разворачиваем аудио задом наперед (реверс) и делаем тише
        right_channel = voice[::-1] * 0.25
        os.remove(mp3_tmp)
        os.remove(wav_tmp)
    except Exception:
        # Фоллбэк без интернета/ffmpeg: морзянка в правом канале
        t = np.linspace(0, 4.0, sr * 4, endpoint=False)
        right_channel = 0.2 * np.sin(2 * np.pi * 880 * t) * (np.sin(2 * np.pi * 3 * t) > 0)

    t_left = np.linspace(0, len(right_channel) / sr, len(right_channel), endpoint=False)
    # В левом канале громкий отвлекающий низкий гул + бипы
    left_channel = 0.6 * np.sin(2 * np.pi * 150 * t_left) + 0.2 * np.sin(2 * np.pi * 440 * t_left)

    stereo = np.column_stack((left_channel, right_channel))
    wavfile.write(f"{BASE_DIR}/audio/05_stereo_reverse.wav", sr, np.int16(np.clip(stereo, -1, 1) * 32767))


# ==========================================
# 5. ВИДЕО С 25-М КАДРОМ И MKV С СУБТИТРАМИ (FFMPEG)
# ==========================================
def gen_videos_ffmpeg(frame25_text, hidden_sub_text):
    """Создает видео с 25-м кадром (0.04с) и MKV со скрытой дорожкой субтитров."""
    frames_dir = f"{BASE_DIR}/video/_frames"
    os.makedirs(frames_dir, exist_ok=True)

    # Генерируем 50 кадров (2 секунды при 25 fps). Кадр №25 (индекс 24) — секретный!
    for i in range(50):
        img = Image.new("RGB", (640, 360), (15, 15, 20))
        draw = ImageDraw.Draw(img)
        if i == 24:
            draw.rectangle([0, 0, 640, 360], fill=(200, 20, 20))
            draw.text((80, 150), frame25_text, fill=(255, 255, 255), font=get_font(36))
        else:
            draw.text((180, 160), f"CAM_04 // REC 00:0{i//25}:{i%25:02d}", fill=(120, 220, 120), font=get_font(24))
        img.save(f"{frames_dir}/frame_{i:03d}.png")

    out_25 = f"{BASE_DIR}/video/01_25th_frame.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "25",
        "-i", f"{frames_dir}/frame_%03d.png",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", out_25
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Очищаем временные кадры
    for f in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, f))
    os.rmdir(frames_dir)

    # Создаем MKV с двумя дорожками субтитров (1-я пустая/обычная, 2-я скрытая)
    srt1 = f"{BASE_DIR}/video/_sub1.srt"
    srt2 = f"{BASE_DIR}/video/_sub2.srt"
    with open(srt1, "w", encoding="utf-8") as f:
        f.write("1\n00:00:00,000 --> 00:00:02,000\n[Помехи на линии связи]\n")
    with open(srt2, "w", encoding="utf-8") as f:
        f.write(f"1\n00:00:00,500 --> 00:00:01,800\n{hidden_sub_text}\n")

    out_mkv = f"{BASE_DIR}/video/02_hidden_subs.mkv"
    subprocess.run([
        "ffmpeg", "-y", "-i", out_25, "-i", srt1, "-i", srt2,
        "-map", "0:v", "-map", "1:s", "-map", "2:s",
        "-c", "copy", "-c:s", "srt",
        "-metadata:s:s:0", "language=rus", "-metadata:s:s:0", "title=Обычные субтитры",
        "-metadata:s:s:1", "language=tlh", "-metadata:s:s:1", "title=НЕ ОТКРЫВАТЬ",
        out_mkv
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    os.remove(srt1)
    os.remove(srt2)


if __name__ == "__main__":
    print("Генерация второй части ARG-ассетов...")
    gen_sstv(SECRETS_PART2["sstv_text"])
    print("[+] SSTV аудио готово")
    gen_braille_sky(SECRETS_PART2["braille_word"])
    print("[+] Звездное небо (Брайль) готово")
    gen_stereogram(SECRETS_PART2["stereogram_text"])
    print("[+] Стереограмма готова")
    gen_stereo_reverse(SECRETS_PART2["stereo_whisper_text"])
    print("[+] Стерео-реверс аудио готово")
    try:
        gen_videos_ffmpeg(SECRETS_PART2["frame25_secret"], SECRETS_PART2["mkv_hidden_sub"])
        print("[+] Видео (25-й кадр и MKV с субтитрами) готовы")
    except Exception as e:
        print(f"[!] Видео пропущено (проверь, установлен ли ffmpeg): {e}")

    print("Все файлы добавлены в ./arg_assets/")