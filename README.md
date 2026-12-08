# Video Storyboard Kit (Python + FFmpeg → PDF)

Convert marketing videos, Video Sales Letters (VSLs), and product demos into clean, chronological **PDF storyboards** with exact `HH:MM:SS` presentation timestamps.

## Features

- **FFprobe Stream Inspection:** Reads exact duration, width, and height before extraction.
- **Two Extraction Modes:**
  - `interval` (`--interval 5.0`): Fixed-cadence frames for predictable pacing audits.
  - `scene` (`--threshold 0.30`): Scene-cut detection via FFmpeg `select='gt(scene,...)'`.
- **Clean Landscape A4 PDF Output:** 3×2 frame grid per page, aspect-ratio-safe thumbnails, frame index, and `HH:MM:SS` timestamp captions.

## Quickstart

```bash
pip install -r requirements.txt
python3 -m storyboard_kit.cli path/to/video.mp4 -o storyboard.pdf --mode interval --interval 5
```

Or use scene-change detection:

```bash
python3 -m storyboard_kit.cli path/to/video.mp4 -o storyboard.pdf --mode scene --threshold 0.30
```

## Run Tests

Requires `ffmpeg` and `ffprobe` on `PATH`:

```bash
python3 -m unittest discover -s tests -v
```

## More Kits & Books

- **Portfolio & Demos:** [mzulfaas.github.io](https://mzulfaas.github.io)
- **Book on Amazon Kindle:** [Production Web Scraping & Resilient Data Pipelines ($9.99)](https://www.amazon.com/dp/B0HSQJFPGZ)
- **Flutter Interview Book on Amazon:** [The Flutter & Mobile Systems Interview Playbook (2027 Edition) ($9.99)](https://www.amazon.com/dp/B0HV54CB8S)
