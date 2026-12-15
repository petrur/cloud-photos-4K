---
name: cloud-photos-4k
description: Convert .jpg, .png and .tiff photos from a shared Google Drive folder into centered, uncropped 3840 x 2160 PNGs with black padding. Use for 4K photo preparation from a Drive folder link.
---

# cloud-photos-4K

Use the Python package three directories above this file's directory. Its root contains src/photos.py, requirements.txt and .venv. Run from that root. On macOS or Linux substitute `.venv/bin/python` for `.venv\Scripts\python.exe` and use `python3` to create the environment.

1. Use the user's Google Drive folder URL. If missing, request the link. The folder and photos must allow access by link without signing in. Do not change sharing settings.
2. Run `.venv\Scripts\python.exe -B src/photos.py "<folder URL>"`. This includes eligible files in subfolders. For a requested sample append `--sample 12` or the requested number. The script selects evenly spaced files in sorted path order. If the environment is missing, create it here with `python -m venv .venv` and install with `.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt`.
3. Check the exit code and the new results folder's report.csv for failed conversions. Report the output directory, counts and any failures. Each run creates a separate directory. Never upload results or change the Drive originals without a separate request.

Only the three listed suffixes match, ignoring case. Verify the actual format while decoding. Use the primary frame of camera JPGs and single-frame PNG or TIFF files. Respect EXIF rotation before scaling. Fit the full photo to the largest rectangle within 3840 x 2160, allowing enlargement or reduction. Center it on black, including side bars for portraits. Output is RGB PNG without original metadata. Each downloaded original is temporary.

For offline regression checks run `.venv\Scripts\python.exe -B src/test_photos.py -v`.
