import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from gtts import gTTS

# ==========================================
# НАСТРОЙКИ СЕКРЕТОВ
# ==========================================
SECRETS_PART3 = {
    # Текст для УВБ-76 (можно вписать реальные координаты точки в Казани)
    "uvb76_message": (
        "Николай Женя Татьяна Иван. "
        "Пять пять точка семь девять шесть один. "
        "Четыре девять точка один ноль шесть четыре. "
        "Повторяю. Пять пять точка семь девять шесть один. "
        "Четыре девять точка один ноль шесть четыре. Прием."
    ),
    # Код для осциллографа (цифры 0-9 и дефис, лучше 4-5 символов для четкости)
    "oscilloscope_code": "2111",
}

BASE_DIR = "arg_assets/audio"
os.makedirs(BASE_DIR, exist_ok=True)


def radio_bandpass(audio, sr, low=300, high=2800):
    """Накладывает эффект старого коротковолнового радиоприемника."""
    sos = butter(4, [low, high], btype="bandpass", fs=sr, output="sos")
    return sosfilt(sos, audio)


# ==========================================
# 1. РАДИОСТАНЦИЯ УВБ-76 («ЖУЖЖАЛКА»)
# ==========================================
def gen_uvb76(message, sr=44100):
    """Генерирует гудки УВБ-76, прерываемые радиопередачей с координатами."""
    # Синтезируем один цикл гудка (0.8с гудок + 1.6с тишина = 25 ударов/мин)
    t_buzz = np.linspace(0, 0.8, int(sr * 0.8), endpoint=False)
    # Характерный грязный тембр жужжалки (основной тон + гармоники)
    buzz_raw = (
        0.5 * np.sin(2 * np.pi * 110 * t_buzz)
        + 0.35 * np.sin(2 * np.pi * 220 * t_buzz)
        + 0.25 * np.sin(2 * np.pi * 330 * t_buzz)
        + 0.15 * np.sin(2 * np.pi * 440 * t_buzz)
    )
    buzz = radio_bandpass(buzz_raw, sr, 100, 1200) * 0.6
    silence = np.zeros(int(sr * 1.6))
    cycle = np.concatenate([buzz, silence])

    # 3 гудка до сообщения и 2 после
    intro = np.tile(cycle, 3)
    outro = np.tile(cycle, 2)

    # Генерируем голос через gTTS и конвертируем в WAV
    mp3_tmp = f"{BASE_DIR}/_uvb_tmp.mp3"
    wav_tmp = f"{BASE_DIR}/_uvb_tmp.wav"
    gTTS(text=message, lang="ru", slow=True).save(mp3_tmp)
    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_tmp, "-ar", str(sr), "-ac", "1", wav_tmp],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
    )
    _, voice_raw = wavfile.read(wav_tmp)
    os.remove(mp3_tmp)
    os.remove(wav_tmp)

    voice = voice_raw.astype(np.float32) / 32768.0
    voice = radio_bandpass(voice, sr, 350, 2600)
    # Легкий клиппинг (перегруз микрофона радиостанции)
    voice = np.tanh(voice * 2.5) * 0.8

    # Склеиваем и добавляем коротковолновый шум эфира
    full = np.concatenate([intro, np.zeros(int(sr * 0.5)), voice, np.zeros(int(sr * 0.5)), outro])
    rng = np.random.default_rng(76)
    static = radio_bandpass(rng.normal(0, 0.15, len(full)), sr, 200, 3500)

    final_audio = np.clip(full + static, -1.0, 1.0)
    wavfile.write(f"{BASE_DIR}/06_uvb76_coords.wav", sr, np.int16(final_audio * 30000))


# ==========================================
# 2. OSCILLOSCOPE MUSIC (X-Y РИСУНОК: БУКВЫ + ЦИФРЫ)
# ==========================================
VECTOR_CHARS = {
    # Цифры и знаки
    "0": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]],
    "1": [[(0.5, 0), (0.5, 1)], [(0.2, 0.8), (0.5, 1)]],
    "2": [[(0, 1), (1, 1), (1, 0.5), (0, 0.5), (0, 0), (1, 0)]],
    "3": [[(0, 1), (1, 1), (1, 0), (0, 0)], [(0.2, 0.5), (1, 0.5)]],
    "4": [[(0, 1), (0, 0.5), (1, 0.5)], [(1, 1), (1, 0)]],
    "5": [[(1, 1), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (0, 0)]],
    "6": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, 0.5), (0, 0.5)]],
    "7": [[(0, 1), (1, 1), (0.4, 0)]],
    "8": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], [(0, 0.5), (1, 0.5)]],
    "9": [[(1, 0), (1, 1), (0, 1), (0, 0.5), (1, 0.5)]],
    "-": [[(0.1, 0.5), (0.9, 0.5)]],
    " ": [],
    # Английский алфавит (A-Z)
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.4), (0.8, 0.4)]],
    "B": [[(0, 0), (0, 1), (0.8, 1), (1, 0.8), (1, 0.65), (0.8, 0.5), (0, 0.5)], [(0.8, 0.5), (1, 0.35), (1, 0.2), (0.8, 0), (0, 0)]],
    "C": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0), (0.8, 0), (1, 0.15)]],
    "D": [[(0, 0), (0, 1), (0.7, 1), (1, 0.7), (1, 0.3), (0.7, 0), (0, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.8, 0.5)]],
    "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.5), (0.8, 0.5)]],
    "G": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0), (0.8, 0), (1, 0.2), (1, 0.5), (0.5, 0.5)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "I": [[(0.2, 1), (0.8, 1)], [(0.5, 1), (0.5, 0)], [(0.2, 0), (0.8, 0)]],
    "J": [[(0.2, 1), (1, 1)], [(0.7, 1), (0.7, 0.2), (0.5, 0), (0.2, 0), (0, 0.2)]],
    "K": [[(0, 0), (0, 1)], [(1, 1), (0, 0.5), (1, 0)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "M": [[(0, 0), (0, 1), (0.5, 0.4), (1, 1), (1, 0)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "O": [[(0.2, 0), (0.8, 0), (1, 0.2), (1, 0.8), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0)]],
    "P": [[(0, 0), (0, 1), (0.8, 1), (1, 0.8), (1, 0.65), (0.8, 0.5), (0, 0.5)]],
    "Q": [[(0.2, 0), (0.8, 0), (1, 0.2), (1, 0.8), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0)], [(0.6, 0.3), (1, 0)]],
    "R": [[(0, 0), (0, 1), (0.8, 1), (1, 0.8), (1, 0.65), (0.8, 0.5), (0, 0.5)], [(0.5, 0.5), (1, 0)]],
    "S": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.65), (0.2, 0.5), (0.8, 0.5), (1, 0.35), (1, 0.2), (0.8, 0), (0.2, 0), (0, 0.15)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "U": [[(0, 1), (0, 0.2), (0.2, 0), (0.8, 0), (1, 0.2), (1, 1)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "W": [[(0, 1), (0.25, 0), (0.5, 0.6), (0.75, 0), (1, 1)]],
    "X": [[(0, 1), (1, 0)], [(1, 1), (0, 0)]],
    "Y": [[(0, 1), (0.5, 0.5), (1, 1)], [(0.5, 0.5), (0.5, 0)]],
    "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]],
}


def gen_oscilloscope_xy(code_str, sr=44100, duration=6.0, fps=50):
    """Кодирует слова и цифры в стерео-сигнал (Левый=X, Правый=Y) для X-Y осциллографа."""
    code_str = code_str.upper()
    segments = []
    spacing = 1.35
    total_w = max(1.0, len(code_str) * spacing - 0.35)
    # Сохраняем пропорции букв, чтобы длинные слова не сплющивались по горизонтали
    scale_x = 1.7 / total_w
    scale_y = min(0.85, scale_x * 1.4)

    for idx, ch in enumerate(code_str):
        strokes = VECTOR_CHARS.get(ch, [])
        offset_x = idx * spacing
        for stroke in strokes:
            for i in range(len(stroke) - 1):
                x0, y0 = stroke[i]
                x1, y1 = stroke[i + 1]
                nx0 = (x0 + offset_x) * scale_x - 0.85
                nx1 = (x1 + offset_x) * scale_x - 0.85
                ny0 = (y0 - 0.5) * scale_y
                ny1 = (y1 - 0.5) * scale_y
                segments.append((nx0, ny0, nx1, ny1))

    if not segments:
        return

    samples_per_frame = sr // fps
    lengths = [np.hypot(x1 - x0, y1 - y0) for x0, y0, x1, y1 in segments]
    total_len = sum(lengths)

    frame_x, frame_y = [], []
    for (x0, y0, x1, y1), seg_len in zip(segments, lengths):
        n_pts = max(2, int((seg_len / total_len) * samples_per_frame))
        frame_x.append(np.linspace(x0, x1, n_pts, endpoint=False))
        frame_y.append(np.linspace(y0, y1, n_pts, endpoint=False))

    fx = np.concatenate(frame_x)
    fy = np.concatenate(frame_y)

    repeats = int(duration * fps)
    left_x = np.tile(fx, repeats)
    right_y = np.tile(fy, repeats)

    stereo = np.column_stack((left_x, right_y))
    wavfile.write(f"{BASE_DIR}/07_oscilloscope_xy.wav", sr, np.int16(np.clip(stereo, -1, 1) * 30000))

if __name__ == "__main__":
    print("Генерация УВБ-76 и Oscilloscope Music...")
    gen_uvb76(SECRETS_PART3["uvb76_message"])
    print("[+] УВБ-76 готова: 06_uvb76_coords.wav")
    gen_oscilloscope_xy(SECRETS_PART3["oscilloscope_code"])
    print("[+] Осциллограф готов: 07_oscilloscope_xy.wav")