"""Convert still photos in a shared Google Drive folder to UHD PNGs and a 4K MP4 slideshow."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit, parse_qs

import gdown
from PIL import Image, ImageOps

from slideshow import DEFAULT_SECONDS, FRAME, duration, render

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {".jpg": "JPEG", ".png": "PNG", ".tiff": "TIFF"}


def folder_url(raw):
    parts = urlsplit(raw.strip().replace(r"https\:", "https:"))
    match = re.fullmatch(r"/drive/(?:u/\d+/)?folders/([\w-]+)/?", parts.path)
    if parts.scheme != "https" or parts.netloc != "drive.google.com" or not match:
        raise ValueError("Expected an HTTPS Google Drive folder link.")
    url = "https://drive.google.com/drive/folders/" + match[1]
    key = parse_qs(parts.query).get("resourcekey", [""])[0]
    if key and re.fullmatch(r"[\w-]+", key):
        url += "?resourcekey=" + key
    return url


def select(files, sample=None):
    valid = sorted((f for f in files if Path(f.path).suffix.lower() in FORMATS),
                   key=lambda f: (f.path.casefold(), f.id))
    if sample is None or sample >= len(valid):
        return valid
    if sample < 1:
        raise ValueError("Sample size must be positive.")
    return [valid[round(i * (len(valid)-1) / max(1, sample-1))] for i in range(sample)]


def convert(source, name, destination):
    expected = FORMATS[Path(name).suffix.lower()]
    with Image.open(source, formats=[expected]) as raw:
        # Some cameras embed an auxiliary image in a multi-picture JPEG.
        if expected == "JPEG":
            raw.seek(0)
        elif getattr(raw, "n_frames", 1) != 1:
            raise ValueError("Only single-frame images are supported.")
        photo = ImageOps.exif_transpose(raw)
        width, height = photo.size
        scale = min(FRAME[0]/width, FRAME[1]/height)
        size = (max(1, round(width*scale)), max(1, round(height*scale)))
        pos = tuple((limit-used)//2 for limit, used in zip(FRAME, size))
        if photo.has_transparency_data:
            rgba = photo.convert("RGBA")
            photo = Image.new("RGB", photo.size, "black")
            photo.paste(rgba, mask=rgba.getchannel("A"))
        elif photo.mode.startswith("I;16"):
            photo = photo.convert("I").point(lambda x: x / 257).convert("RGB")
        else:
            photo = photo.convert("RGB")
        frame = Image.new("RGB", FRAME, "black")
        frame.paste(photo.resize(size, Image.Resampling.LANCZOS), pos)
        # A fresh canvas also avoids copying location or camera metadata.
        with destination.open("xb") as output:
            frame.save(output, format="PNG", compress_level=2)
        return (width, height, *size, *pos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", help="Publicly readable Drive folder URL")
    parser.add_argument("--sample", type=int, help="Select N evenly spaced eligible files")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seconds", type=duration, default=DEFAULT_SECONDS,
                      help="Seconds per photo in the MP4 (default 3)")
    mode.add_argument("--photos-only", action="store_true", help="Skip the slideshow")
    args = parser.parse_args()
    url = folder_url(args.url or input("Google Drive folder URL: "))
    tmp = ROOT / "tmp"
    tmp.mkdir(exist_ok=True)
    files = gdown.download_folder(url=url, output=str(tmp), skip_download=True,
                                  use_cookies=False, quiet=True, timeout=(15, 60))
    chosen = select(files, args.sample)
    print(f"{len(files)} listed, {len(select(files))} eligible, {len(chosen)} selected.", flush=True)
    if not chosen:
        return 1
    run = ROOT / "results" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    run.mkdir(parents=True)
    print(run, flush=True)
    frames = []
    errors = 0
    with (run / "report.csv").open("x", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report)
        writer.writerow(["original", "output", "width", "height", "fit_width", "fit_height",
                         "pad_left", "pad_top", "status"])
        for index, file in enumerate(chosen, 1):
            stem = re.sub(r"[^\w -]", "_", Path(file.path).stem)[:55]
            out = run / f"{index:04d}_{stem}_4K.png"
            original = file.path
            if original.lstrip().startswith(("=", "+", "-", "@")):
                original = "'" + original
            try:
                if not re.fullmatch(r"[\w-]+", file.id):
                    raise ValueError("Invalid Drive file ID")
                with tempfile.TemporaryDirectory(dir=tmp) as work:
                    source = Path(work) / "photo"
                    gdown.download(id=file.id, output=str(source), quiet=True, use_cookies=False,
                                   timeout=(15, 90), retries=2)
                    staged = Path(work) / "frame.png"
                    stats = convert(source, file.path, staged)
                    staged.rename(out)
                frames.append(out)
                writer.writerow([original, out.name, *stats, "ok"])
                print(index, stats, flush=True)
            except Exception as exc:
                errors += 1
                writer.writerow([original, "", *[""]*6, type(exc).__name__])
                print(index, type(exc).__name__, str(exc)[:180], file=sys.stderr, flush=True)
            report.flush()
    print(f"{len(chosen)-errors} converted, {errors} failed.")
    if frames and not args.photos_only:
        print("Encoding 4K slideshow...", flush=True)
        try:
            render(frames, run / "slideshow.mp4", args.seconds)
        except Exception as exc:
            print(f"Video failed: {exc}. Converted photos are in {run}", file=sys.stderr)
            return 1
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
