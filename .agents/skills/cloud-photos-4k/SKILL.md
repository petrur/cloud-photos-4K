---
name: cloud-photos-4k
description: Create a 4K MP4 slideshow and uncropped PNGs from a shared Google Drive folder or make a timed video from existing 4K photo results. Supports custom seconds per photo and defaults to 3 seconds.
---

# cloud-photos-4K

Use the Python package three directories above this file's directory. Its root contains src/photos.py, requirements.txt and .venv. Run from that root. On macOS or Linux substitute `.venv/bin/python` for `.venv\Scripts\python.exe` and use `python3` to create the environment.

Create a silent 3840 x 2160 H.264 MP4 by default. Use **3 seconds per photo** without asking when the user gives no duration. For a requested duration append `--seconds 2.5` with the user's positive number. Timing rounds to whole frames at 30 fps, minimum one frame. Use `--photos-only` for image-only Drive requests.

Check the environment first. If it is missing, create it with `python -m venv .venv`. Install missing or updated dependencies, including PyAV, with `.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt`.

For an existing conversion, run `.venv\Scripts\python.exe -B src/slideshow.py "<results folder>"` with the optional duration. This uses numbered *_4K.png files in order without accessing Drive and saves slideshow-3s.mp4 or the corresponding custom duration filename alongside them. Preserve existing videos. If the requested output already exists, report it and check before replacing it.

For a new conversion from Google Drive, follow these steps.

1. Use the user's Google Drive folder URL. If missing, request the link. The folder and photos must allow access by link without signing in. Do not change sharing settings.
2. Run `.venv\Scripts\python.exe -B src/photos.py "<folder URL>"`. This includes eligible files in subfolders. For a requested sample append `--sample 12` or the requested number. The script selects evenly spaced files in sorted path order.
3. Check the exit code and the new results folder's report.csv for failed conversions. Report the slideshow.mp4 path, actual duration, counts and any failures. The video includes only successful conversions in report order. Each run creates a separate directory. Never upload results or change the Drive originals without a separate request.

Select only `.jpg`, `.png` and `.tiff`, ignoring case. Verify the actual format while decoding. Use the primary frame of camera JPGs and single-frame PNG or TIFF files. Respect EXIF rotation before scaling. Fit the full photo to the largest rectangle within 3840 x 2160, allowing enlargement or reduction. Center it on black, including side bars for portraits. Output is RGB PNG without original metadata. Each downloaded original is temporary.

For offline regression checks run `.venv\Scripts\python.exe -B src/test_photos.py -v`.
