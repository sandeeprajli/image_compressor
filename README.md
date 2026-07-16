# Bulk Image Compressor

A GUI application to batch compress and resize images with multiple compression modes.

## Features

- **Select Input Folder** via file browser
- **Select Output Folder** (optional — defaults to `<input_folder>_compressed`)
- **4 Compression Modes:**

| Mode | Description |
|---|---|
| **JPEG Quality** | Set JPEG quality 1–100 (lower = smaller file, more compression) |
| **Max Resolution** | Resize images that exceed a max width × height (e.g. 2560×1440) |
| **Target File Size** | Automatically adjusts quality (and resizes if needed) to hit a target KB per image |
| **Scale by Percentage** | Reduce dimensions to a percentage of original (e.g. 50% = half size) |

- Progress bar with per-file status
- Threaded processing — UI stays responsive
- Supports `.jpg`, `.jpeg`, `.png`, `.webp` input formats
- Outputs all images as optimized `.jpg`

## Quick Start

### 1. Install Python 3.10+

**macOS (Homebrew):**
```bash
brew install python@3.13 python-tk@3.13
```

**Linux:**
```bash
sudo apt install python3 python3-venv python3-tk
```

**Windows:** Download from [python.org](https://www.python.org/downloads/)

### 2. Run the setup script

```bash
./setup.sh
```

### 3. Run the app

```bash
.venv/bin/python main.py
```

## Manual Setup

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
