"""Chronological PDF storyboard renderer built with ReportLab."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from .extractor import ExtractedFrame, VideoMeta


def build_storyboard_pdf(
    frames: list[ExtractedFrame],
    out_pdf: Path,
    meta: VideoMeta,
    title: str | None = None,
    cols: int = 3,
    rows: int = 2,
) -> Path:
    """Render extracted video frames into a clean landscape PDF storyboard."""
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    page_w, page_h = landscape(A4)
    c = canvas.Canvas(str(out_pdf), pagesize=(page_w, page_h))

    margin_x = 32
    header_h = 54
    footer_h = 26
    gap_x = 14
    gap_y = 18

    usable_w = page_w - 2 * margin_x
    usable_h = page_h - header_h - footer_h - 16
    cell_w = (usable_w - (cols - 1) * gap_x) / cols
    cell_h = (usable_h - (rows - 1) * gap_y) / rows
    per_page = cols * rows
    total_pages = max(1, (len(frames) + per_page - 1) // per_page)
    doc_title = title or meta.filename

    for page_idx in range(total_pages):
        # Header bar
        c.setFillColor(colors.HexColor("#0F172A"))
        c.rect(0, page_h - header_h, page_w, header_h, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(margin_x, page_h - 24, f"Storyboard: {doc_title}")
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.HexColor("#94A3B8"))
        c.drawString(
            margin_x,
            page_h - 40,
            f"Source: {meta.filename}  |  {meta.width}x{meta.height}  |  "
            f"Duration: {meta.duration_sec:.1f}s  |  Frames: {len(frames)}",
        )

        chunk = frames[page_idx * per_page : (page_idx + 1) * per_page]
        for slot, frame in enumerate(chunk):
            r = slot // cols
            col = slot % cols
            x = margin_x + col * (cell_w + gap_x)
            top_y = page_h - header_h - 14 - r * (cell_h + gap_y)
            y = top_y - cell_h

            # Card container
            c.setStrokeColor(colors.HexColor("#CBD5E1"))
            c.setFillColor(colors.HexColor("#F8FAFC"))
            c.roundRect(x, y, cell_w, cell_h, 4, stroke=1, fill=1)

            # Fit image inside card above caption strip
            caption_h = 22
            img_box_w = cell_w - 8
            img_box_h = cell_h - caption_h - 8

            with Image.open(frame.image_path) as im:
                iw, ih = im.size
            scale = min(img_box_w / max(1, iw), img_box_h / max(1, ih))
            draw_w, draw_h = iw * scale, ih * scale
            draw_x = x + (cell_w - draw_w) / 2
            draw_y = y + caption_h + 4 + (img_box_h - draw_h) / 2

            c.drawImage(
                ImageReader(str(frame.image_path)),
                draw_x,
                draw_y,
                width=draw_w,
                height=draw_h,
                preserveAspectRatio=True,
            )

            # Caption strip
            c.setFillColor(colors.HexColor("#0F172A"))
            c.setFont("Helvetica-Bold", 8.5)
            c.drawString(x + 8, y + 7, f"#{frame.index:02d}")
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Courier-Bold", 8.5)
            c.drawRightString(x + cell_w - 8, y + 7, frame.timestamp_label)

        # Footer
        c.setFillColor(colors.HexColor("#64748B"))
        c.setFont("Helvetica", 8)
        c.drawCentredString(page_w / 2, 10, f"Page {page_idx + 1} of {total_pages}")
        c.showPage()

    c.save()
    return out_pdf
