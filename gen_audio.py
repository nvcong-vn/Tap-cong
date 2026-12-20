# Tạo file giọng đọc VieNeu-TTS cho game "Vườn số của bé".
# Chạy trong thư mục repo:  python gen_audio.py
# Cần: pip install vieneu  (GPU: cài torch CUDA trước, xem README của VieNeu-TTS) và FFmpeg.
import os, subprocess, sys
from vieneu import Vieneu

VOICE = os.environ.get("VIENEU_VOICE")  # để trống = giọng mặc định; xem tên bằng: python gen_audio.py --voices

tts = Vieneu()
if "--voices" in sys.argv:
    for label, vid in tts.list_preset_voices():
        print(vid, "-", label)
    sys.exit()

lines = {f"c{n}": f"Có tất cả {n} quả." for n in range(1, 6)}
lines.update({f"{a}-{b}": f"{a} cộng {b} bằng {a + b}." for a in range(1, 10) for b in range(1, 11 - a)})
assert len(lines) == 50

os.makedirs("audio", exist_ok=True)
for key, text in lines.items():
    mp3 = os.path.join("audio", key + ".mp3")
    if os.path.exists(mp3):
        continue
    audio = tts.infer(text, voice=VOICE) if VOICE else tts.infer(text)
    tts.save(audio, "tmp.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "tmp.wav", "-ac", "1", "-b:a", "64k", mp3], check=True)
    print("OK", mp3, "-", text)
os.remove("tmp.wav") if os.path.exists("tmp.wav") else None
print("Xong", len(lines), "file trong thư mục audio/")
