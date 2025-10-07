# Timelapse Capture System

A Python-based timelapse capture system that captures frames from a YouTube livestream at regular intervals and compiles them into timelapse videos.

## Features

- **Automated Frame Capture**: Captures frames from YouTube livestreams at configurable intervals
- **Daily Organization**: Automatically organizes frames by date with per-day frame numbering
- **Timelapse Generation**: Creates sunrise and sunset timelapse videos from captured frames
- **Automatic Cleanup**: Removes old raw frames after a configurable retention period
- **Environment-Based Configuration**: All settings managed via `.env` file

## Requirements

### System Dependencies
- **Python 3.13.5+**
- **ffmpeg**: Video processing tool (must be installed system-wide)
  ```bash
  sudo apt-get install ffmpeg  # Debian/Ubuntu
  # or
  brew install ffmpeg  # macOS
  ```

### Python Dependencies
- `python-dotenv`: Environment variable management
- `streamlink`: Stream downloading utility

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd timelapse_lamai
   ```

2. **Set up Python virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Python dependencies**

   Using `uv` (recommended):
   ```bash
   uv pip install -r requirements.txt
   ```

   Or using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Configuration

All configuration is done via the `.env` file. Copy `.env.example` to `.env` and adjust the values:

### Capture Settings
- `YOUTUBE_URL`: URL of the YouTube livestream to capture
- `INTERVAL_SECONDS`: Time between frame captures (default: 30)
- `FRAME_COUNTER_FILE`: Path to frame counter JSON file

### Output Settings
- `OUTPUT_DIR`: Directory for raw captured frames (default: `./timelapses/raw`)
- `TIMELAPSE_OUTPUT_DIR`: Directory for compiled videos (default: `./timelapses`)

### Timelapse Time Ranges
Time ranges are in HHMM format (e.g., 430 = 4:30 AM):
- `SUNRISE_START_TIME`: Start time for sunrise timelapse (default: 430)
- `SUNRISE_END_TIME`: End time for sunrise timelapse (default: 1000)
- `SUNSET_START_TIME`: Start time for sunset timelapse (default: 1730)
- `SUNSET_END_TIME`: End time for sunset timelapse (default: 1930)

### Retention Settings
- `RETENTION_DAYS`: Number of days to keep raw frames (default: 2)

## Usage

### Capturing Frames

Start the frame capture process:

```bash
python3 main.py
```

The script will:
- Capture frames at the configured interval
- Save frames to `timelapses/raw/YYYY_MM_DD/frame_XXXXX.png`
- Automatically create new directories when the date changes
- Track frame numbers per day in `frame_counter.json`
- Continue until stopped with `Ctrl+C`

### Creating Timelapse Videos

Generate timelapse videos from captured frames:

```bash
python3 make_timelapse.py
```

The script will:
- Process all date directories in `timelapses/raw/`
- Create sunrise and sunset timelapses based on configured time ranges
- Save videos as `timelapses/YYYY_MM_DD_sunrise.mp4` and `timelapses/YYYY_MM_DD_sunset.mp4`
- Delete raw frame folders older than `RETENTION_DAYS`

## Project Structure

```
timelapse_lamai/
├── main.py                  # Frame capture script
├── make_timelapse.py        # Timelapse video generation script
├── requirements.txt         # Python dependencies
├── .env                     # Environment configuration (not in git)
├── .env.example            # Example configuration template
├── .gitignore              # Git ignore rules
├── frame_counter.json      # Frame counter tracking (auto-generated)
├── CLAUDE.md               # Claude Code project instructions
└── timelapses/             # Output directory (auto-generated)
    ├── raw/                # Raw captured frames by date
    │   └── YYYY_MM_DD/
    │       └── frame_XXXXX.png
    ├── YYYY_MM_DD_sunrise.mp4
    └── YYYY_MM_DD_sunset.mp4
```

## How It Works

### Frame Capture Process
1. **streamlink** downloads a 1-second video segment from the livestream
2. **ffmpeg** extracts a single frame from the video segment
3. Frame is saved with sequential numbering per date
4. Temporary video file is cleaned up
5. Process repeats after the configured interval

### Timelapse Generation
1. Scans all date directories for frames
2. Filters frames by modification time to match sunrise/sunset ranges
3. Uses ffmpeg's concat demuxer to create smooth timelapse videos
4. Each frame displays for 0.04 seconds (25 FPS)
5. Removes raw frames older than retention period

## Running as a Background Service

For continuous operation, consider running the capture script as a systemd service or using tools like `screen` or `tmux`:

```bash
# Using screen
screen -S timelapse
python3 main.py
# Detach with Ctrl+A, D

# Reattach later
screen -r timelapse
```

## Troubleshooting

### "streamlink not found"
Ensure streamlink is installed in your virtual environment:
```bash
uv pip install streamlink
```

### "ffmpeg not found"
Install ffmpeg system-wide (not via pip):
```bash
sudo apt-get install ffmpeg
```

### Frames not captured
- Check that the YouTube URL is valid and the stream is live
- Verify internet connectivity
- Check logs in the terminal output

### Timelapse videos have no frames
- Verify that frames exist in the raw directories
- Check that frame modification times fall within configured time ranges
- Adjust `TIME_RANGES` in `.env` if needed

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
