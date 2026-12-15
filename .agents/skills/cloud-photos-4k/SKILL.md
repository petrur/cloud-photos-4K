---
name: cloud-photos-4k
description: Convert shared Google Drive photos to uncropped 4K PNGs and a timed MP4 slideshow, export photos only, or regenerate a video from a previous conversion without downloading the photos again.
---

# cloud-photos-4K

## Choose the input

- For a new Drive conversion, use the supplied Google Drive folder URL. Ask for the link if missing. The folder and files must allow downloads without sign-in. Leave Drive files and sharing settings unchanged.
- For a new video or timing change from an existing conversion, reuse the requested results folder locally. If several runs could match, clarify which one. Resolve relative input paths against the user's working directory before changing directories.

## Locate the package

Resolve this SKILL.md to its physical path first, including any Windows directory junction. In Python, `Path(skill_file).resolve().parents[3]` gives the package root. Confirm it contains `src/photos.py`, `src/slideshow.py` and `requirements.txt`. Run commands there so a linked project uses the converter's own environment.

Use the package's `.venv`. If missing, create it with `python -m venv .venv` (tested with Python 3.14). For missing or outdated dependencies run `.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt`. Both modes import PyAV. On macOS or Linux use `python3` for setup and `.venv/bin/python` for execution.

## Run the converter

Use one command below. Replace the quoted placeholders and pass the URL or path as one argument.

```powershell
# Google Drive to numbered PNGs, report.csv and slideshow.mp4
.\.venv\Scripts\python.exe -B src/photos.py "<Drive folder URL>"

# Previous conversion to a new MP4, without Drive access
.\.venv\Scripts\python.exe -B src/slideshow.py "<absolute results folder>"
```

- **Timing** defaults to **3 seconds per photo**. Omit the option without asking if the user gives no duration. For a requested positive number, append `--seconds 2.5` with that value. One duration applies to all photos. The silent 3840 x 2160 H.264 video uses straight cuts at 30 fps. Timing rounds to whole frames with a minimum of one frame per photo.
- **Drive only** accepts `--sample N` for a positive integer sample evenly spaced across sorted eligible paths, including subfolders. Omit it for the full folder. For images alone use `--photos-only` and omit `--seconds`. Sampling works with either mode.
- **Existing results** must contain numbered 3840 x 2160 PNGs such as `0001_beach_4K.png`. The script sorts by numeric prefix and writes `slideshow-3s.mp4` or the corresponding custom duration filename beside the PNGs. It refuses to overwrite a video. Preserve existing files and report any conflict.

Drive conversion accepts only .jpg, .png and .tiff, ignoring case. It uses the primary JPEG frame or a single-frame PNG or TIFF, applies EXIF orientation, fits without cropping and centers the result on black. Portraits have black side margins.

## Verify and report

Check the exit code and the actual outputs. For Drive runs, inspect the printed `results/<timestamp>` directory and its `report.csv`. No eligible photos can mean no output directory. A nonzero exit can still leave usable PNGs or a partial slideshow containing only successful conversions in report order. If encoding alone failed, use the local command after resolving the error.

Link the generated MP4 when present, report the encoded photo count and actual duration from the encoder, and identify any skipped failures. For photos-only requests, link the PNG directory and report instead.

For offline regression checks run `.\.venv\Scripts\python.exe -B src/test_photos.py -v`.
