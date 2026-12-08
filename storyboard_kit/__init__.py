__version__ = "1.0.0"

from .extractor import ExtractedFrame, VideoMeta, extract_frames, probe_video
from .pdf_builder import build_storyboard_pdf

__all__ = [
    "ExtractedFrame",
    "VideoMeta",
    "probe_video",
    "extract_frames",
    "build_storyboard_pdf",
]
