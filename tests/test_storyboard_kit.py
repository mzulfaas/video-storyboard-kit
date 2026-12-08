import subprocess
import tempfile
import unittest
from pathlib import Path
from pypdf import PdfReader

from storyboard_kit import build_storyboard_pdf, extract_frames, probe_video


class TestStoryboardKit(unittest.TestCase):
    def test_end_to_end_synthetic_video_to_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            sample_mp4 = tmp_dir / "sample_vsl.mp4"
            out_pdf = tmp_dir / "storyboard.pdf"

            # Generate a 6-second synthetic test video via FFmpeg
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc2=size=640x360:rate=10:duration=6",
                    "-pix_fmt",
                    "yuv420p",
                    str(sample_mp4),
                ],
                capture_output=True,
                check=True,
            )

            meta = probe_video(sample_mp4)
            self.assertGreaterEqual(meta.duration_sec, 5.5)
            self.assertEqual(meta.width, 640)
            self.assertEqual(meta.height, 360)

            frames = extract_frames(
                sample_mp4,
                tmp_dir / "frames",
                mode="interval",
                interval_sec=2.0,
            )
            self.assertGreaterEqual(len(frames), 3)
            self.assertEqual(frames[0].timestamp_label, "00:00:00")

            build_storyboard_pdf(frames, out_pdf, meta=meta, title="VSL Test Clip")
            self.assertTrue(out_pdf.exists())

            reader = PdfReader(str(out_pdf))
            self.assertEqual(len(reader.pages), 1)
            page_text = reader.pages[0].extract_text() or ""
            self.assertIn("VSL Test Clip", page_text)
            self.assertIn("00:00:00", page_text)


if __name__ == "__main__":
    unittest.main()
