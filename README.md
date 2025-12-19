# Video-Toolbox

![Version](https://img.shields.io/badge/version-1.2-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

> [繁體中文說明文件](./README_zh-TW.md)

A powerful FFmpeg-based batch video processing automation tool with a bilingual CLI interface.

---

## Features

### Video Frame Interpolation

- Generate smooth motion with AI-powered frame interpolation (`minterpolate`)
- Target FPS options: **24 fps** (cinematic), **30 fps** (standard), **60 fps** (smooth)

### Video Conversion & Transcoding

- **MP4 (H.264)** - Universal compatibility
- **MP4 (H.265/HEVC)** - High compression ratio, smaller file size
- **MP4 (AV1)** - Next-generation codec, excellent quality (GPU requires RTX 40+)
- **MKV** - Lossless stream copy
- **MOV** - Apple ProRes/H.264 compatible
- **GIF** - High-quality animated image output

### Audio Extraction

- Extract audio tracks to **MP3** format with high quality (VBR Q2)

### Hardware Acceleration

- **CPU Mode**: High quality, maximum compatibility
- **GPU Mode**: NVIDIA NVENC hardware encoding for ultra-fast processing

### Bilingual Interface

- **English** and **Traditional Chinese** (繁體中文) support
- Language selection at startup

---

## Requirements

- **Python 3.10+**
- **FFmpeg** (auto-managed via `imageio-ffmpeg` or system installation)
- **NVIDIA GPU** (optional, for hardware acceleration)

---

## Quick Start

### Windows

```batch
# Double-click or run in terminal
start.bat
```

### macOS / Linux

```bash
chmod +x start.sh
./start.sh
```

The launcher will automatically:

1. Create a Python virtual environment (`venv/`)
2. Install required dependencies
3. Start the application with your selected language

---

## Usage

### Workflow

1. **Select Language** - Choose English or Traditional Chinese at startup
2. **Enter Input Path** - Single file or folder (recursive processing supported)
3. **Enter Output Path** - Destination folder (defaults to output folder)
4. **Choose Function** - Interpolation, Conversion, or Audio Extraction
5. **Select Hardware** - CPU or GPU (NVIDIA NVENC)
6. **Configure Options** - FPS or output format
7. **Confirm & Execute** - Review settings and start processing
8. **View Report** - See success/failure statistics

---

## Supported Video Formats

| Input Formats | Output Formats |
|---------------|----------------|
| MP4, MKV, AVI, MOV, FLV, WMV, TS, WebM, M4V | MP4, MKV, MOV, GIF, MP3 |

---

## Advanced Configuration

### GPU Encoding Presets

| Codec | NVENC Encoder | Preset | Notes |
|-------|---------------|--------|-------|
| H.264 | `h264_nvenc` | P4 | Quality/Speed balance |
| H.265 | `hevc_nvenc` | P4 | High compression |
| AV1 | `av1_nvenc` | P4 | RTX 40 series only |

---

## License

MIT License - Feel free to use, modify, and distribute.

---

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.
