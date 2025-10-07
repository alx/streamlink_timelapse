#!/usr/bin/env python3
import subprocess
import os
from pathlib import Path
from datetime import datetime, timedelta
import tempfile
import shutil
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OUTPUT_DIR = Path(os.getenv("TIMELAPSE_OUTPUT_DIR", "timelapses"))
RAW_DIR = OUTPUT_DIR / "raw"
TIME_RANGES = {
    "sunrise": (
        int(os.getenv("SUNRISE_START_TIME", "430")),
        int(os.getenv("SUNRISE_END_TIME", "1000"))
    ),
    "sunset": (
        int(os.getenv("SUNSET_START_TIME", "1730")),
        int(os.getenv("SUNSET_END_TIME", "1930"))
    )
}
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "2"))

OUTPUT_DIR.mkdir(exist_ok=True)

for date_dir in sorted(RAW_DIR.glob("20??_??_??")):
    if not date_dir.is_dir():
        continue
    date = date_dir.name

    for category, (start_time, end_time) in TIME_RANGES.items():
        frames = []
        for frame_file in sorted(date_dir.glob("frame_*.png"), key=lambda f: int(f.stem.split('_')[1])):
            mtime = datetime.fromtimestamp(frame_file.stat().st_mtime)
            file_time = mtime.hour * 100 + mtime.minute
            if start_time <= file_time <= end_time:
                frames.append(frame_file)

        if frames:
            output_file = OUTPUT_DIR / f"{date}_{category}.mp4"
            if output_file.exists():
                print(f"Skipping {output_file} (already exists)")
                continue

            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                for i, frame in enumerate(frames):
                    f.write(f"file '{frame.absolute()}'\n")
                    if i < len(frames) - 1:
                        f.write("duration 0.04\n")
                f.write("duration 0.04\n")
                concat_file = f.name

            subprocess.run(
                ["ffmpeg", "-f", "concat", "-safe", "0", "-i", concat_file, "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", "-crf", "23", "-y", str(output_file)],
                check=True
            )
            Path(concat_file).unlink()
            print(f"Created {output_file} with {len(frames)} frames")

# Delete raw folders older than RETENTION_DAYS
cutoff_time = time.time() - (RETENTION_DAYS * 24 * 60 * 60)
for date_dir in sorted(RAW_DIR.glob("20??_??_??")):
    if not date_dir.is_dir():
        continue
    if date_dir.stat().st_mtime < cutoff_time:
        shutil.rmtree(date_dir)
        print(f"Deleted old raw folder: {date_dir}")
