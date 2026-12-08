"""FFprobe metadata inspection and FFmpeg chronological keyframe extraction."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VideoMeta:
    """Video stream metadata parsed from ffprobe."""

    filename: str
    duration_sec: float
    width: int
    height: int


@dataclass(frozen=True)
class ExtractedFrame:
    """Single extracted storyboard frame with its presentation timestamp."""

    index: int
    timestamp_sec: float
    image_path: Path

    @property
    def timestamp_label(self) -> str:
        """Format timestamp as HH:MM:SS."""
        total = max(0, int(round(self.timestamp_sec)))
        hrs, rem = divmod(total, 3600)
        mins, secs = divmod(rem, 60)
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"


def probe_video(video_path: Path) -> VideoMeta:
    """Inspect video duration and dimensions using ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    payload = json.loads(res.stdout)

    vstream = next(
        (s for s in payload.get("streams", []) if s.get("codec_type") == "video"),
        {},
    )
    duration = float(
        payload.get("format", {}).get("duration")
        or vstream.get("duration")
        or 0.0
    )
    return VideoMeta(
        filename=video_path.name,
        duration_sec=duration,
        width=int(vstream.get("width", 0)),
        height=int(vstream.get("height", 0)),
    )


def extract_frames(
    video_path: Path,
    out_dir: Path,
    mode: str = "interval",
    interval_sec: float = 5.0,
    scene_threshold: float = 0.30,
    max_frames: int = 120,
) -> list[ExtractedFrame]:
    """Extract chronological JPEG frames via FFmpeg (`interval` or `scene` mode)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.jpg"):
        old.unlink()

    if mode == "scene":
        vf = f"select='gt(scene,{scene_threshold})',showinfo"
        vsync = "vfr"
    else:
        vf = f"fps=1/{max(0.5, interval_sec)},showinfo"
        vsync = "vfr"

    pattern = str(out_dir / "frame_%04d.jpg")
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vf",
        vf,
        "-fps_mode",
        vsync,
        "-frames:v",
        str(max_frames),
        "-q:v",
        "3",
        pattern,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    pts_matches = re.findall(r"pts_time:([0-9]+(?:\.[0-9]+)?)", res.stderr)
    image_files = sorted(out_dir.glob("frame_*.jpg"))

    frames: list[ExtractedFrame] = []
    for idx, img_path in enumerate(image_files):
        ts = (
            float(pts_matches[idx])
            if idx < len(pts_matches)
            else idx * interval_sec
        )
        frames.append(ExtractedFrame(index=idx + 1, timestamp_sec=ts, image_path=img_path))
    return frames
