# convert_batch.py
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from pydub import AudioSegment
import shutil

# ---------- กำหนดพาธ FFmpeg ----------
AudioSegment.converter = r"C:\ffmpeg-7.1.1-essentials_build\bin\ffmpeg.exe"
# -------------------------------------

# ---------- ตั้งค่าตามต้องการ ----------
INPUT_DIR   = Path("./wav")   # โฟลเดอร์ที่เก็บไฟล์ .wav
OUTPUT_DIR  = Path("./mp3")   # โฟลเดอร์ปลายทางสำหรับไฟล์ .mp3
BITRATE     = "96k"           # 64k / 96k / 128k ฯลฯ
MAX_WORKERS = 4               # จำนวนเธรดแปลงพร้อมกัน
# ---------------------------------------

# สร้างโฟลเดอร์ OUTPUT ถ้ายังไม่มี
OUTPUT_DIR.mkdir(exist_ok=True)

def convert(wav_path: Path):
    mp3_temp = wav_path.with_suffix(".mp3")          # ชื่อไฟล์ .mp3 ชั่วคราว (ในโฟลเดอร์เดียวกับ .wav)
    mp3_dest = OUTPUT_DIR / mp3_temp.name            # ตำแหน่งปลายทางในโฟลเดอร์ mp3

    try:
        # แปลง WAV → MP3 (โมโน + bitrate ตามกำหนด)
        audio = AudioSegment.from_wav(wav_path)
        audio.export(
            mp3_temp,
            format="mp3",
            bitrate=BITRATE,
            parameters=["-ac", "1"]                  # โมโน
        )

        # ย้ายไฟล์ .mp3 ไปยังโฟลเดอร์ปลายทาง
        shutil.move(mp3_temp, mp3_dest)

        return f"✅ {wav_path.name} → {mp3_dest.name}"
    except Exception as e:
        # ลบไฟล์ชั่วคราวถ้าเกิดข้อผิดพลาด
        if mp3_temp.exists():
            mp3_temp.unlink(missing_ok=True)
        return f"❌ {wav_path.name} : {e}"

def main():
    wav_files = list(INPUT_DIR.glob("*.wav"))
    if not wav_files:
        print("ไม่พบไฟล์ WAV ในโฟลเดอร์", INPUT_DIR)
        return

    print(f"พบ {len(wav_files)} ไฟล์ เตรียมแปลงเป็น MP3 ({BITRATE}, โมโน)...")
    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(convert, f): f for f in wav_files}
        for fut in as_completed(futures):
            results.append(fut.result())

    print("\nสรุปผล:")
    for line in results:
        print(" ", line)

if __name__ == "__main__":
    main()
