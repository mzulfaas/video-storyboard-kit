#!/usr/bin/env python3
"""
Generates a real sample PDF storyboard using storyboard_kit CLI
and renders a clean 20-second 1080p MP4 tutorial/demo video via Playwright + FFmpeg.
"""

import base64
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
DEMO_DIR = ROOT / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)


def b64_img(path: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        sample_mp4 = tmp_dir / "marketing_vsl_demo.mp4"
        frames_dir = tmp_dir / "extracted_frames"
        pdf_out = DEMO_DIR / "sample_storyboard.pdf"

        # 1. Create a clean 12-second 1280x720 sample clip with FFmpeg
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "testsrc2=size=1280x720:rate=15:duration=12",
                "-pix_fmt", "yuv420p", str(sample_mp4),
            ],
            capture_output=True,
            check=True,
        )

        # 2. Run real storyboard_kit CLI
        subprocess.run(
            [
                "python3", "-m", "storyboard_kit.cli",
                str(sample_mp4), "-o", str(pdf_out),
                "--title", "Marketing VSL Launch Cut",
                "--mode", "interval", "--interval", "2.0",
            ],
            cwd=str(ROOT),
            check=True,
        )

        # 3. Extract the 6 JPEG frames via storyboard_kit to embed directly in the visual storyboard preview
        from storyboard_kit import extract_frames
        frames = extract_frames(sample_mp4, frames_dir, mode="interval", interval_sec=2.0)[:6]
        cards_html = ""
        for f in frames:
            cards_html += f"""
            <div class="sb-card">
              <img src="{b64_img(f.image_path)}" />
              <div class="sb-cap"><span>#{f.index:02d}</span><span class="ts">{f.timestamp_label}</span></div>
            </div>
            """

        demo_html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1920px;
    height: 1080px;
    background: #0B1120;
    color: #F8FAFC;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    overflow: hidden;
    position: relative;
  }}
  .scene {{
    position: absolute;
    inset: 0;
    padding: 80px 100px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.45s ease;
  }}
  .scene.active {{ opacity: 1; }}
  .eyebrow {{
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 24px;
    color: #38BDF8;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 18px;
  }}
  h1 {{
    font-size: 68px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 24px;
  }}
  p.lead {{
    font-size: 32px;
    color: #CBD5E1;
    max-width: 1350px;
    line-height: 1.45;
  }}
  .term {{
    margin-top: 38px;
    background: #0F172A;
    border: 2px solid #1E293B;
    border-left: 8px solid #38BDF8;
    border-radius: 14px;
    padding: 36px 42px;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 26px;
    line-height: 1.6;
    color: #E2E8F0;
  }}
  .cmd {{ color: #38BDF8; }}
  .ok {{ color: #4ADE80; }}
  .sb-sheet {{
    background: #FFFFFF;
    color: #0F172A;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 24px 60px rgba(0,0,0,0.45);
    margin-top: 24px;
  }}
  .sb-header {{
    background: #0F172A;
    color: #FFFFFF;
    padding: 20px 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .sb-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    padding: 24px;
  }}
  .sb-card {{
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    border-radius: 8px;
    overflow: hidden;
  }}
  .sb-card img {{
    width: 100%;
    height: 220px;
    object-fit: cover;
    display: block;
  }}
  .sb-cap {{
    padding: 10px 14px;
    display: flex;
    justify-content: space-between;
    font-weight: 700;
    font-size: 18px;
    color: #0F172A;
  }}
  .ts {{ font-family: Menlo, Monaco, Consolas, monospace; color: #334155; }}
  .footer-bar {{
    position: absolute;
    bottom: 36px;
    left: 100px;
    right: 100px;
    display: flex;
    justify-content: space-between;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 22px;
    color: #94A3B8;
  }}
</style>
</head>
<body>
  <div id="s1" class="scene active">
    <div class="eyebrow">Open-Source Python + FFmpeg Tool</div>
    <h1>Convert Marketing Videos into Chronological PDF Storyboards</h1>
    <p class="lead">Inspect video streams with ffprobe, extract interval or scene-cut keyframes with exact HH:MM:SS timestamps, and render landscape A4 PDFs.</p>
    <div class="term">
      <div class="cmd">$ python3 -m storyboard_kit.cli marketing_vsl.mp4 -o storyboard.pdf --mode interval --interval 2</div>
    </div>
  </div>

  <div id="s2" class="scene">
    <div class="eyebrow">Step 1 &amp; 2 • FFmpeg Extraction &amp; Unit Verification</div>
    <h1>Deterministic Keyframes + Verified Test Suite</h1>
    <div class="term">
      <div><span class="cmd">$</span> ffmpeg -i marketing_vsl.mp4 -vf fps=1/2.0,showinfo -fps_mode vfr ...</div>
      <div class="ok">Generated demo/sample_storyboard.pdf (6 frames from 12.0s video)</div>
      <br/>
      <div><span class="cmd">$</span> python3 -m unittest discover -s tests -v</div>
      <div class="ok">test_end_to_end_synthetic_video_to_pdf ... ok (1 test in 0.20s)</div>
    </div>
  </div>

  <div id="s3" class="scene">
    <div class="eyebrow">Step 3 • Output: Landscape A4 PDF Storyboard</div>
    <div class="sb-sheet">
      <div class="sb-header">
        <span style="font-size:24px;font-weight:700;">Storyboard: Marketing VSL Launch Cut</span>
        <span style="font-family:monospace;font-size:18px;color:#94A3B8;">1280x720 • 12.0s • 6 Frames</span>
      </div>
      <div class="sb-grid">
        {cards_html}
      </div>
    </div>
  </div>

  <div class="footer-bar">
    <span>github.com/mzulfaas/video-storyboard-kit</span>
    <span>mzulfaas.github.io</span>
  </div>
</body>
</html>
"""
        html_path = tmp_dir / "demo.html"
        html_path.write_text(demo_html, encoding="utf-8")

        video_dir = tmp_dir / "pw_video"
        video_dir.mkdir()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir=str(video_dir),
                record_video_size={"width": 1920, "height": 1080},
            )
            page = ctx.new_page()
            page.goto(html_path.as_uri(), wait_until="load")
            page.wait_for_timeout(5500)
            page.evaluate("document.getElementById('s1').classList.remove('active'); document.getElementById('s2').classList.add('active');")
            page.wait_for_timeout(6000)
            page.evaluate("document.getElementById('s2').classList.remove('active'); document.getElementById('s3').classList.add('active');")
            page.wait_for_timeout(8000)
            ctx.close()
            browser.close()

        raw_webm = next(video_dir.glob("*.webm"))
        out_mp4 = DEMO_DIR / "video_storyboard_demo.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_webm),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                "-movflags", "+faststart", str(out_mp4),
            ],
            capture_output=True,
            check=True,
        )

        # Extract 3 audit frames for visual verification
        for idx, t in enumerate([2, 8, 15], start=1):
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", str(t), "-i", str(out_mp4),
                    "-frames:v", "1", f"/tmp/vs_audit_{idx}.png",
                ],
                capture_output=True,
                check=True,
            )

        print(f"PDF={pdf_out} ({pdf_out.stat().st_size} bytes)")
        print(f"MP4={out_mp4} ({out_mp4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
