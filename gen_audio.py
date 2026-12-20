# Tạo file giọng đọc VieNeu-TTS cho game "Vườn số của bé".
# Chạy trong thư mục repo:  python gen_audio.py   (luôn tạo lại cả 50 file)
# Cần: pip install vieneu "tokenizers<1" và FFmpeg.
# Mỗi câu đọc theo từng cụm ("3" · "cộng 2" · "bằng 5"), đọc chậm lại, chèn khoảng nghỉ cho đủ TOTAL giây.
import os, subprocess, sys
import numpy as np
import soundfile as sf
from vieneu import Vieneu

TOTAL = 4.0   # độ dài mỗi câu (giây)
TEMPO = 0.85  # <1 = đọc chậm hơn; thấp quá giọng sẽ méo
VOICE = os.environ.get("VIENEU_VOICE")  # để trống = giọng mặc định; xem tên bằng: python gen_audio.py --voices

tts = Vieneu()
if "--voices" in sys.argv:
    for label, vid in tts.list_preset_voices():
        print(vid, "-", label)
    sys.exit()

lines = {f"c{n}": ["Có tất cả", f"{n} quả."] for n in range(1, 6)}
lines.update({f"{a}-{b}": [f"{a}", f"cộng {b}", f"bằng {a + b}."] for a in range(1, 10) for b in range(1, 11 - a)})
assert len(lines) == 50


def speak(text):
    audio = tts.infer(text, voice=VOICE) if VOICE else tts.infer(text)
    tts.save(audio, "tmp.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "tmp.wav", "-ac", "1",
                    "-af", f"atempo={TEMPO},silenceremove=start_periods=1:start_threshold=-45dB:"
                           "stop_periods=1:stop_threshold=-45dB:stop_duration=0.2",
                    "tmp_slow.wav"], check=True)
    data, sr = sf.read("tmp_slow.wav", dtype="float32")
    return data, sr


os.makedirs("audio", exist_ok=True)
for key, parts in lines.items():
    segs = [speak(p) for p in parts]
    sr = segs[0][1]
    voiced = sum(len(d) for d, _ in segs) / sr
    gap = max(0.3, (TOTAL - 0.2 - voiced) / (len(segs) - 1))  # 0.2s đệm ở đầu
    out = [np.zeros(int(0.2 * sr), "float32")]
    for i, (d, _) in enumerate(segs):
        out.append(d)
        if i < len(segs) - 1:
            out.append(np.zeros(int(gap * sr), "float32"))
    wav = np.concatenate(out)
    wav = np.pad(wav, (0, max(0, int(TOTAL * sr) - len(wav))))  # đủ TOTAL giây nếu còn thiếu
    sf.write("tmp_full.wav", wav, sr)
    mp3 = os.path.join("audio", key + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "tmp_full.wav", "-b:a", "64k", mp3], check=True)
    print(f"OK {mp3} ({len(wav) / sr:.1f}s) - {' '.join(parts)}")

for f in ("tmp.wav", "tmp_slow.wav", "tmp_full.wav"):
    if os.path.exists(f):
        os.remove(f)
print("Xong", len(lines), "file trong thư mục audio/")
