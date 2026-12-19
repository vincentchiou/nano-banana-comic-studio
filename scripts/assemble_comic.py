#!/usr/bin/env python3
"""
Comic Page Assembler & Decoupled Speech-Bubble Lettering Tool.

Security design:
- Enforces strict workspace path containment (prevents path traversal).
- Uses Pillow (PIL) only; zero shell execution, eval, exec, or network access.
"""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def safe_resolve_path(base_dir: Path, relative_or_subpath: str | Path) -> Path:
    """Resolve a path and verify it stays strictly inside base_dir."""
    base_resolved = base_dir.resolve()
    candidate = (base_resolved / Path(relative_or_subpath)).resolve()
    try:
        candidate.relative_to(base_resolved)
    except ValueError as exc:
        raise ValueError(
            f"Security error: path '{relative_or_subpath}' escapes project directory '{base_resolved}'."
        ) from exc
    return candidate


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Locate a CJK-capable system font or fall back to Pillow default."""
    candidates = [
        "C:/Windows/Fonts/msjh.ttc",      # Microsoft JhengHei (Windows)
        "C:/Windows/Fonts/msyh.ttc",      # Microsoft YaHei (Windows)
        "/System/Library/Fonts/PingFang.ttc",  # macOS
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",  # Linux
    ]
    for font_path in candidates:
        if Path(font_path).is_file():
            try:
                return ImageFont.truetype(font_path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def overlay_bubbles(img: Image.Image, dialogues: list[dict]) -> Image.Image:
    """Overlay clean speech/narration bubbles onto a panel image."""
    if not dialogues:
        return img

    canvas = img.copy().convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    w, h = canvas.size
    font_size = max(18, w // 28)
    font = get_font(font_size)

    y_cursor = int(h * 0.04)
    for item in dialogues:
        text = item.get("text", "").strip()
        if not text:
            continue
        bubble_type = item.get("bubble_type", "speech")
        position = item.get("position", "top-right")

        wrapped = "\n".join(textwrap.wrap(text, width=12))
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=6)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]

        pad_x, pad_y = 18, 12
        bw = tw + pad_x * 2
        bh = th + pad_y * 2

        if "left" in position:
            bx = int(w * 0.04)
        elif "center" in position:
            bx = max(10, (w - bw) // 2)
        else:
            bx = max(10, w - bw - int(w * 0.04))

        by = y_cursor
        rect = [bx, by, bx + bw, by + bh]

        if bubble_type == "narration":
            draw.rectangle(rect, fill=(255, 250, 220, 235), outline=(30, 30, 30, 255), width=3)
        else:
            draw.rounded_rectangle(
                rect, radius=18, fill=(255, 255, 255, 240), outline=(20, 20, 20, 255), width=3
            )

        draw.multiline_text(
            (bx + pad_x, by + pad_y),
            wrapped,
            fill=(20, 20, 20, 255),
            font=font,
            spacing=6,
        )
        y_cursor += bh + 12

    return canvas.convert("RGB")


def stitch_vertical(images: list[Image.Image], gutter: int = 24) -> Image.Image:
    """Stitch images vertically (for webtoon or yonkoma strips)."""
    target_w = max(img.width for img in images)
    resized = []
    for img in images:
        if img.width != target_w:
            new_h = int(img.height * (target_w / img.width))
            resized.append(img.resize((target_w, new_h), Image.Resampling.LANCZOS))
        else:
            resized.append(img)

    total_h = sum(img.height for img in resized) + gutter * (len(resized) + 1)
    page = Image.new("RGB", (target_w + gutter * 2, total_h), (255, 255, 255))
    y = gutter
    for img in resized:
        page.paste(img, (gutter, y))
        y += img.height + gutter
    return page


def stitch_grid(images: list[Image.Image], cols: int = 2, gutter: int = 24) -> Image.Image:
    """Stitch images into a balanced comic page grid."""
    cell_w = max(img.width for img in images)
    cell_h = max(img.height for img in images)
    rows = (len(images) + cols - 1) // cols

    page_w = cols * cell_w + (cols + 1) * gutter
    page_h = rows * cell_h + (rows + 1) * gutter
    page = Image.new("RGB", (page_w, page_h), (255, 255, 255))

    for idx, img in enumerate(images):
        r, c = divmod(idx, cols)
        fitted = img.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        x = gutter + c * (cell_w + gutter)
        y = gutter + r * (cell_h + gutter)
        page.paste(fitted, (x, y))
    return page


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble comic pages and export PDF.")
    parser.add_argument("--project", required=True, help="Path to comic project directory.")
    parser.add_argument("--lettering", action="store_true", help="Overlay decoupled speech bubbles.")
    args = parser.parse_args()

    project_dir = Path(args.project).resolve()
    sb_path = safe_resolve_path(project_dir, "storyboard.json")
    with sb_path.open("r", encoding="utf-8") as f:
        storyboard = json.load(f)

    layout = storyboard.get("layout", "standard")
    pages_out: list[Image.Image] = []
    pages_dir = safe_resolve_path(project_dir, "pages")
    output_dir = safe_resolve_path(project_dir, "output")
    pages_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    for page_obj in storyboard.get("pages", []):
        page_num = page_obj.get("page_number", len(pages_out) + 1)
        panel_imgs: list[Image.Image] = []
        for panel in page_obj.get("panels", []):
            panel_id = panel.get("panel_id")
            if not panel_id:
                continue
            p_path = safe_resolve_path(project_dir, Path("panels") / f"{panel_id}.png")
            if not p_path.is_file():
                print(f"[WARN] Missing panel {p_path}, skipping.")
                continue
            with Image.open(p_path) as raw_img:
                img = raw_img.convert("RGB")
            if args.lettering:
                img = overlay_bubbles(img, panel.get("dialogue", []))
            panel_imgs.append(img)

        if not panel_imgs:
            continue

        if layout in {"webtoon", "yonkoma"}:
            page_img = stitch_vertical(panel_imgs)
        else:
            cols = 1 if layout == "cinematic" else 2
            page_img = stitch_grid(panel_imgs, cols=cols)

        page_file = pages_dir / f"page_{page_num:02d}.png"
        page_img.save(page_file)
        pages_out.append(page_img)
        print(f"[PAGE] Saved {page_file}")

    if pages_out:
        pdf_path = safe_resolve_path(output_dir, f"{storyboard.get('project', 'comic')}.pdf")
        pages_out[0].save(
            pdf_path,
            save_all=True,
            append_images=pages_out[1:],
        )
        print(f"[PDF] Exported {pdf_path}")
    else:
        print("No pages assembled (no rendered panels found).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
