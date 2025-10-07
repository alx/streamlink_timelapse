#!/usr/bin/env python3

import subprocess
import time
import os
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
YOUTUBE_URL = os.getenv("YOUTUBE_URL", "https://www.youtube.com/watch?v=LepRHs2meyY")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./timelapses/raw")
INTERVAL_SECONDS = int(os.getenv("INTERVAL_SECONDS", "30"))
FRAME_COUNTER_FILE = os.getenv("FRAME_COUNTER_FILE", "./frame_counter.json")

def get_date_dir():
    """Get the current date directory in YYYY_MM_DD format"""
    return datetime.now().strftime("%Y_%m_%d")

def load_frame_counter():
    """Load frame counter for the current date"""
    try:
        if os.path.exists(FRAME_COUNTER_FILE):
            with open(FRAME_COUNTER_FILE, 'r') as f:
                counters = json.load(f)
        else:
            counters = {}

        current_date = get_date_dir()
        return counters.get(current_date, 0)
    except (json.JSONDecodeError, FileNotFoundError):
        return 0

def save_frame_counter(frame_number):
    """Save frame counter for the current date"""
    try:
        if os.path.exists(FRAME_COUNTER_FILE):
            with open(FRAME_COUNTER_FILE, 'r') as f:
                counters = json.load(f)
        else:
            counters = {}

        current_date = get_date_dir()
        counters[current_date] = frame_number

        with open(FRAME_COUNTER_FILE, 'w') as f:
            json.dump(counters, f, indent=2)
    except Exception as e:
        print(f"Warning: Could not save frame counter: {e}")

def get_next_frame_info():
    """Get the output directory and frame number for the next frame"""
    current_date = get_date_dir()
    output_dir = Path(OUTPUT_DIR) / current_date

    # Create directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Load current frame counter and increment
    frame_number = load_frame_counter() + 1

    return output_dir, frame_number, current_date

def capture_frame():
    """Capture a single frame from the stream"""
    # Compute output directory and frame number each time
    output_dir, frame_number, current_date = get_next_frame_info()

    temp_video = "one_second.mp4"
    output_frame = output_dir / f"frame_{frame_number:05d}.png"
    
    try:
        # Run streamlink command
        print(f"Capturing frame {frame_number}...")
        streamlink_cmd = [
            "streamlink", 
            "--force",
            "-o", temp_video,
            "--hls-duration", "1",
            YOUTUBE_URL,
            "best"
        ]
        subprocess.run(streamlink_cmd, check=True, capture_output=True)
        
        # Run ffmpeg command
        ffmpeg_cmd = [
            "ffmpeg", 
            "-i", temp_video,
            "-q:v", "31",
            "-update", "true",
            "-y",  # Overwrite output file
            output_frame
        ]
        subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
        
        # Clean up temp file
        if os.path.exists(temp_video):
            os.remove(temp_video)
            
        print(f"Frame {frame_number} saved: {output_frame}")

        # Save frame counter after successful capture
        save_frame_counter(frame_number)

        return True, current_date, frame_number

    except subprocess.CalledProcessError as e:
        print(f"Error capturing frame {frame_number}: {e}")
        print(f"Command that failed: {' '.join(e.cmd)}")
        print(f"Return code: {e.returncode}")
        if e.stdout:
            print(f"STDOUT: {e.stdout.decode('utf-8', errors='ignore')}")
        if e.stderr:
            print(f"STDERR: {e.stderr.decode('utf-8', errors='ignore')}")
        # Clean up temp file on error
        if os.path.exists(temp_video):
            os.remove(temp_video)
        return False, None, None
    except KeyboardInterrupt:
        # Clean up on interruption
        if os.path.exists(temp_video):
            os.remove(temp_video)
        raise

def main():
    """Main capture loop"""
    print(f"Starting timelapse capture...")
    print(f"Capture interval: {INTERVAL_SECONDS} seconds")
    print("Press Ctrl+C to stop")
    print("Directory and frame numbering computed for each frame (handles date transitions)")

    last_date = None
    total_frames = 0

    try:
        while True:
            success, current_date, frame_number = capture_frame()

            if success:
                total_frames += 1

                # Check if date changed
                if last_date and current_date != last_date:
                    print(f"📅 Date changed from {last_date} to {current_date} - starting new daily sequence")

                last_date = current_date
                print(f"📁 {current_date}/frame_{frame_number:05d}.png (total: {total_frames})")

            print(f"Waiting {INTERVAL_SECONDS} seconds...")
            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print(f"\nCapture stopped.")
        print(f"Total frames captured this session: {total_frames}")
        if last_date:
            print(f"Last date: {last_date}")

if __name__ == "__main__":
    main()
