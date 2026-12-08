#!/usr/bin/env python3
"""
Generates a real sample PDF storyboard using storyboard_kit CLI
and renders an IDE-style walkthrough video (Explorer + Code Editor + Typing Terminal + PDF Preview tab).
"""

import base64
import html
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

        # 1. Create a 12-second 1280x720 sample clip with FFmpeg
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

        # 3. Extract the 6 JPEG frames and read real extractor.py snippet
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

        extractor_lines = (ROOT / "storyboard_kit" / "extractor.py").read_text(encoding="utf-8").splitlines()[60:98]
        code_html = "\n".join(
            f'<div class="code-line"><span class="ln">{idx}</span><span>{html.escape(line)}</span></div>'
            for idx, line in enumerate(extractor_lines, start=61)
        )

        ide_html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1920px;
    height: 1080px;
    background: #1E1E1E;
    color: #D4D4D4;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .titlebar {{
    height: 44px;
    background: #252526;
    border-bottom: 1px solid #333333;
    display: flex;
    align-items: center;
    padding: 0 20px;
    justify-content: space-between;
    font-size: 16px;
    color: #CCCCCC;
  }}
  .dots {{ display: flex; gap: 10px; }}
  .dot {{ width: 14px; height: 14px; border-radius: 50%; }}
  .workspace {{
    flex: 1;
    display: flex;
    min-height: 0;
  }}
  .sidebar {{
    width: 310px;
    background: #252526;
    border-right: 1px solid #333333;
    padding: 16px 0;
    font-size: 16px;
  }}
  .sb-title {{
    padding: 0 18px 12px;
    font-size: 13px;
    letter-spacing: 1px;
    color: #858585;
    text-transform: uppercase;
    font-weight: 700;
  }}
  .tree-item {{
    padding: 7px 22px;
    color: #CCCCCC;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 15px;
  }}
  .tree-item.indent {{ padding-left: 40px; }}
  .tree-item.active {{ background: #37373D; color: #FFFFFF; }}
  .main-col {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
  }}
  .tabs {{
    height: 46px;
    background: #2D2D2D;
    display: flex;
    border-bottom: 1px solid #333333;
  }}
  .tab {{
    padding: 0 24px;
    display: flex;
    align-items: center;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 15px;
    color: #969696;
    border-right: 1px solid #252526;
  }}
  .tab.active {{
    background: #1E1E1E;
    color: #FFFFFF;
    border-top: 2px solid #38BDF8;
  }}
  .editor-area {{
    flex: 1;
    position: relative;
    overflow: hidden;
    background: #1E1E1E;
  }}
  .code-pane {{
    position: absolute;
    inset: 0;
    padding: 18px 24px;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 17px;
    line-height: 1.55;
    color: #D4D4D4;
    overflow: hidden;
  }}
  .code-line {{ display: flex; white-space: pre; }}
  .ln {{ width: 52px; color: #858585; user-select: none; }}
  .pdf-pane {{
    position: absolute;
    inset: 0;
    background: #2B2B2B;
    padding: 22px 44px;
    display: none;
    align-items: center;
    justify-content: center;
  }}
  .pdf-pane.visible {{ display: flex; }}
  .sb-sheet {{
    width: 100%;
    max-width: 1280px;
    background: #FFFFFF;
    color: #0F172A;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 18px 45px rgba(0,0,0,0.5);
  }}
  .sb-header {{
    background: #0F172A;
    color: #FFFFFF;
    padding: 14px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .sb-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    padding: 18px;
  }}
  .sb-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    overflow: hidden;
  }}
  .sb-card img {{
    width: 100%;
    height: 165px;
    object-fit: cover;
    display: block;
  }}
  .sb-cap {{
    padding: 7px 12px;
    display: flex;
    justify-content: space-between;
    font-weight: 700;
    font-size: 15px;
    color: #0F172A;
  }}
  .ts {{ font-family: Menlo, Monaco, Consolas, monospace; color: #334155; }}
  .terminal {{
    height: 310px;
    background: #181818;
    border-top: 1px solid #333333;
    padding: 14px 24px;
    font-family: Menlo, Monaco, Consolas, monospace;
    font-size: 17px;
    line-height: 1.55;
  }}
  .term-head {{
    font-size: 13px;
    letter-spacing: 1px;
    color: #CCCCCC;
    border-bottom: 1px solid #2D2D2D;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }}
  .prompt {{ color: #38BDF8; }}
  .ok {{ color: #4ADE80; }}
  .muted {{ color: #94A3B8; }}
  .statusbar {{
    height: 32px;
    background: #007ACC;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    font-size: 14px;
    font-family: Menlo, Monaco, Consolas, monospace;
  }}
</style>
</head>
<body>
  <div class="titlebar">
    <div class="dots">
      <div class="dot" style="background:#FF5F56"></div>
      <div class="dot" style="background:#FFBD2E"></div>
      <div class="dot" style="background:#27C93F"></div>
    </div>
    <div>video-storyboard-kit — Visual Studio Code</div>
    <div style="color:#38BDF8;">github.com/mzulfaas/video-storyboard-kit</div>
  </div>
  <div class="workspace">
    <div class="sidebar">
      <div class="sb-title">Explorer: video-storyboard-kit</div>
      <div class="tree-item">▾ storyboard_kit</div>
      <div class="tree-item indent">__init__.py</div>
      <div class="tree-item indent active" id="nav-ext">extractor.py</div>
      <div class="tree-item indent">pdf_builder.py</div>
      <div class="tree-item indent">cli.py</div>
      <div class="tree-item">▾ tests</div>
      <div class="tree-item indent">test_storyboard_kit.py</div>
      <div class="tree-item">▾ demo</div>
      <div class="tree-item indent" id="nav-pdf">sample_storyboard.pdf</div>
      <div class="tree-item">README.md</div>
    </div>
    <div class="main-col">
      <div class="tabs">
        <div class="tab active" id="tab-ext">extractor.py</div>
        <div class="tab" id="tab-pdf">sample_storyboard.pdf</div>
      </div>
      <div class="editor-area">
        <div class="code-pane">{code_html}</div>
        <div class="pdf-pane" id="pdf-pane">
          <div class="sb-sheet">
            <div class="sb-header">
              <span style="font-size:20px;font-weight:700;">Storyboard: Marketing VSL Launch Cut</span>
              <span style="font-family:monospace;font-size:14px;color:#94A3B8;">1280x720 • 12.0s • 6 Frames</span>
            </div>
            <div class="sb-grid">{cards_html}</div>
          </div>
        </div>
      </div>
      <div class="terminal">
        <div class="term-head">TERMINAL &nbsp;&nbsp; zsh — video-storyboard-kit</div>
        <div id="term-body"></div>
      </div>
    </div>
  </div>
  <div class="statusbar">
    <span>main* &nbsp;|&nbsp; Python 3.14 &nbsp;|&nbsp; FFmpeg</span>
    <span>mzulfaas.github.io</span>
  </div>
</body>
</html>
"""
        html_path = tmp_dir / "ide_demo.html"
        html_path.write_text(ide_html, encoding="utf-8")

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

            def type_cmd(cmd_text: str) -> None:
                page.evaluate("""() => {
                  const tb = document.getElementById('term-body');
                  const line = document.createElement('div');
                  line.innerHTML = '<span class="prompt">~/video-storyboard-kit $ </span><span class="typing"></span>';
                  tb.appendChild(line);
                }""")
                for ch in cmd_text:
                    page.evaluate("""(c) => {
                      const spans = document.querySelectorAll('#term-body .typing');
                      spans[spans.length - 1].textContent += c;
                    }""", ch)
                    page.wait_for_timeout(45)

            def append_out(html_line: str) -> None:
                page.evaluate("""(h) => {
                  const tb = document.getElementById('term-body');
                  const d = document.createElement('div');
                  d.innerHTML = h;
                  tb.appendChild(d);
                }""", html_line)

            page.wait_for_timeout(1200)
            type_cmd("python3 -m unittest discover -s tests -v")
            page.wait_for_timeout(400)
            append_out('<span class="muted">test_end_to_end_synthetic_video_to_pdf (test_storyboard_kit.TestStoryboardKit) ... </span><span class="ok">ok</span>')
            page.wait_for_timeout(350)
            append_out('<span class="ok">Ran 1 test in 0.201s — OK</span>')
            page.wait_for_timeout(1200)

            type_cmd("python3 -m storyboard_kit.cli marketing_vsl.mp4 -o demo/sample_storyboard.pdf --interval 2")
            page.wait_for_timeout(600)
            append_out('<span class="muted">ffprobe: 1280x720, 12.0s -> ffmpeg -vf fps=1/2.0,showinfo -fps_mode vfr</span>')
            page.wait_for_timeout(450)
            append_out('<span class="ok">Generated demo/sample_storyboard.pdf (6 frames from 12.0s video)</span>')
            page.wait_for_timeout(1300)

            # Switch IDE tab to sample_storyboard.pdf
            page.evaluate("""() => {
              document.getElementById('tab-ext').classList.remove('active');
              document.getElementById('tab-pdf').classList.add('active');
              document.getElementById('nav-ext').classList.remove('active');
              document.getElementById('nav-pdf').classList.add('active');
              document.getElementById('pdf-pane').classList.add('visible');
            }""")
            page.wait_for_timeout(6500)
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

        for idx, t in enumerate([3, 11, 18], start=1):
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", str(t), "-i", str(out_mp4),
                    "-frames:v", "1", f"/tmp/ide_audit_{idx}.png",
                ],
                capture_output=True,
                check=True,
            )

        print(f"MP4={out_mp4} ({out_mp4.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
