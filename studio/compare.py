"""Build side-by-side comparison video and still sheets against a Reference Video."""

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from studio.config import find_ffmpeg, find_ffprobe

# drawtext crashes ffmpeg on Windows unless it is given a font file.
FONT = r"fontfile='C\:/Windows/Fonts/arialbd.ttf'"


def probe_duration(video_path: Path) -> float:
    """Return video duration in seconds using ffprobe."""
    ffprobe = find_ffprobe()
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def extract_frame(video_path: Path, timestamp_sec: float, out_png: Path) -> None:
    """Extract a single frame at timestamp_sec."""
    ffmpeg = find_ffmpeg()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        f"{timestamp_sec:.3f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(out_png),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def build_side_by_side_video(
    ref_video: Path,
    ours_video: Path,
    out_video: Path,
    panel_width: int = 720,
    panel_height: int = 1280,
) -> None:
    """Create a labeled side-by-side H.264 MP4 (Reference left, Ours right)."""
    ffmpeg = find_ffmpeg()
    ours_dur = probe_duration(ours_video)
    out_video.parent.mkdir(parents=True, exist_ok=True)

    filter_complex = (
        f"[0:v]trim=duration={ours_dur:.3f},setpts=PTS-STARTPTS,"
        f"scale={panel_width}:{panel_height}:flags=lanczos,"
        f"drawbox=x=0:y=0:w={panel_width}:h=64:color=black@0.75:t=fill,"
        f"drawtext={FONT}:text='REFERENCE':fontcolor=white:fontsize=34:x=(w-text_w)/2:y=16[ref];"
        f"[1:v]setpts=PTS-STARTPTS,"
        f"scale={panel_width}:{panel_height}:flags=lanczos,"
        f"drawbox=x=0:y=0:w={panel_width}:h=64:color=black@0.75:t=fill,"
        f"drawtext={FONT}:text='OURS (LOOK TEST)':fontcolor=yellow:fontsize=34:x=(w-text_w)/2:y=16[ours];"
        f"[ref][ours]hstack=inputs=2[v]"
    )
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(ref_video),
        "-i",
        str(ours_video),
        "-filter_complex",
        filter_complex,
        "-map",
        "[v]",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_video),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def _load_font(size: int) -> ImageFont.ImageFont:
    for candidate in [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def build_still_sheet(
    pairs: list[dict],
    ref_video: Path,
    ours_video: Path,
    out_sheet: Path,
    temp_dir: Path,
    cell_w: int = 450,
    cell_h: int = 800,
) -> None:
    """Create a paired side-by-side comparison still sheet.

    Each pair dict: {"label": str, "ref_time": float, "ours_time": float}.
    """
    temp_dir.mkdir(parents=True, exist_ok=True)
    header_h = 56
    pair_gap = 20
    inner_gap = 6
    margin = 20

    pair_w = cell_w * 2 + inner_gap
    cols = 2 if len(pairs) > 2 else len(pairs)
    rows = (len(pairs) + cols - 1) // cols

    canvas_w = margin * 2 + cols * pair_w + (cols - 1) * pair_gap
    canvas_h = margin * 2 + rows * (header_h + cell_h) + (rows - 1) * pair_gap

    sheet = Image.new("RGB", (canvas_w, canvas_h), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    title_font = _load_font(24)
    sub_font = _load_font(18)

    for idx, pair in enumerate(pairs):
        col = idx % cols
        row = idx // cols
        x0 = margin + col * (pair_w + pair_gap)
        y0 = margin + row * (header_h + cell_h + pair_gap)

        ref_png = temp_dir / f"pair_{idx:02d}_ref.png"
        ours_png = temp_dir / f"pair_{idx:02d}_ours.png"
        extract_frame(ref_video, pair["ref_time"], ref_png)
        extract_frame(ours_video, pair["ours_time"], ours_png)

        ref_img = Image.open(ref_png).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        ours_img = Image.open(ours_png).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)

        draw.text((x0, y0 + 4), pair["label"], fill=(245, 245, 245), font=title_font)
        draw.text(
            (x0, y0 + 32),
            f"REF ({pair['ref_time']:.2f}s)",
            fill=(170, 210, 255),
            font=sub_font,
        )
        draw.text(
            (x0 + cell_w + inner_gap, y0 + 32),
            f"OURS ({pair['ours_time']:.2f}s)",
            fill=(255, 225, 130),
            font=sub_font,
        )

        sheet.paste(ref_img, (x0, y0 + header_h))
        sheet.paste(ours_img, (x0 + cell_w + inner_gap, y0 + header_h))

    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_sheet, quality=94)
