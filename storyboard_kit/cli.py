"""Command-line interface for Video Storyboard Kit."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from .extractor import extract_frames, probe_video
from .pdf_builder import build_storyboard_pdf


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert marketing/VSL videos into chronological PDF storyboards."
    )
    parser.add_argument("video", type=Path, help="Path to input MP4/MOV/MKV video")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output PDF path")
    parser.add_argument("--title", type=str, default=None, help="Storyboard header title")
    parser.add_argument(
        "--mode",
        choices=["interval", "scene"],
        default="interval",
        help="Frame extraction mode (default: interval)",
    )
    parser.add_argument("--interval", type=float, default=5.0, help="Seconds between frames in interval mode")
    parser.add_argument("--threshold", type=float, default=0.30, help="Scene change threshold (0.1-0.9)")
    parser.add_argument("--max-frames", type=int, default=120, help="Safety cap on extracted frames")
    args = parser.parse_args()

    meta = probe_video(args.video)
    with tempfile.TemporaryDirectory() as tmp:
        frames = extract_frames(
            args.video,
            Path(tmp),
            mode=args.mode,
            interval_sec=args.interval,
            scene_threshold=args.threshold,
            max_frames=args.max_frames,
        )
        build_storyboard_pdf(frames, args.output, meta=meta, title=args.title)

    print(f"Generated {args.output} ({len(frames)} frames from {meta.duration_sec:.1f}s video)")


if __name__ == "__main__":
    main()
