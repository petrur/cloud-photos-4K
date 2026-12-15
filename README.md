# cloud-photos-4K

Turn a shared Google Drive folder into a set of **3840 x 2160 PNG photos** for a video timeline, slideshow or 4K display. Each photo stays upright and keeps its proportions. The script scales the whole picture to fit and centers it on black.

You can run the Python program directly or ask Codex to run it with the included `$cloud-photos-4k` skill. Both use the same code. The skill ID uses lowercase letters because Codex requires them.

## Before you start

- Use a folder you have permission to download. The folder and its images must be accessible by link without signing in. Check the link in a private browser window. Keep sensitive folders private if that access is inappropriate.
- The program currently supports Google Drive. It reads shared links without browser cookies, a Google account or an API key.
- Install Python 3.14 and Git, or use GitHub's **Code > Download ZIP** and extract the archive. The tested environment is Windows with Python 3.14.2. The commands for macOS and Linux are provided for convenience.
- Allow space for every output PNG and one temporary download. A PNG can be larger than the original JPG. Start with a small sample before running a large folder.

## Quick start

### 1. Get the project

Run these commands in a terminal. If you downloaded a ZIP, open a terminal in the extracted folder containing `src/` and `requirements.txt` and skip this step.

```sh
git clone https://github.com/petrur/cloud-photos-4K.git
cd cloud-photos-4K
```

### 2. Create an isolated Python environment

Run the commands for your operating system from the project folder. This installs the pinned dependencies into the project's own `.venv` directory. You can use its Python executable directly without activating it.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/photos.py --sample 3
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/photos.py --sample 3
```

### 3. Paste your folder link

In Google Drive, open the photo folder and choose **Share > Copy link**. When the program asks for the URL, paste the link and press Enter. It should look like `https://drive.google.com/drive/folders/FOLDER_ID?usp=sharing`.

The program lists the folder, selects up to three eligible photos and prints the output directory. Open that directory to check the photos and the conversion report.

### 4. Process the entire folder

Omit `--sample` to process **every eligible photo, including photos in subfolders**. You can supply the URL in quotes or let the program prompt you. Replace `FOLDER_ID` with the actual folder ID.

```powershell
.\.venv\Scripts\python.exe src/photos.py "https://drive.google.com/drive/folders/FOLDER_ID"
```

On macOS or Linux use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

| Argument | Behavior |
| --- | --- |
| Folder URL | Optional on the command line. The script prompts for it if omitted. Use a folder link, not a single-file link. |
| `--sample 12` | Select up to 12 files evenly across the eligible paths in alphabetical order. A sample of one takes the first file. |
| `--help` | Print usage without contacting Google Drive. |

Sampling lists the folder before downloading the selected photos. It does not choose by orientation or randomly. Subsequent runs create separate directories, even if the input is unchanged.

## Use it as a Codex skill

Open the **cloned repository root** as your Codex project so that Codex can discover [the skill](.agents/skills/cloud-photos-4k/SKILL.md) and access the Python files it needs. Keep the whole repository together. Start a new chat in that project and try this prompt with your own link.

```text
Use $cloud-photos-4k to convert a sample of 12 photos from
https://drive.google.com/drive/folders/FOLDER_ID
Show me the results folder and report any failures.
```

The skill tells Codex how to run the converter and check the report. It needs permission to read the shared folder over the network and write local files. The standalone script works independently of Codex.

## What happens to each image?

The program selects files ending in **.jpg, .png or .tiff** regardless of capitalization. It checks the actual file format when decoding. It skips other extensions, including `.jpeg`, `.tif`, `.heic`, GIFs and videos. Camera JPGs with auxiliary images use the first frame. Animated PNGs and multipage TIFFs fail the single-frame check.

After applying EXIF rotation, the program uses the smaller of the two scale factors, `3840 / width` and `2160 / height`. It rounds the scaled dimensions to whole pixels and uses Lanczos resampling. Any leftover space becomes black padding. Opposite margins differ by at most one pixel.

| Original after rotation | Photo inside the frame | Black padding |
| --- | --- | --- |
| 6000 x 4000 landscape | 3240 x 2160 | 300 px on each side |
| 4000 x 6000 portrait | 1440 x 2160 | 1200 px on each side |
| 1920 x 1080 widescreen | 3840 x 2160 | None |
| 4000 x 1000 panorama | 3840 x 960 | 600 px above and below |

All output files are 8-bit RGB PNGs. Transparent areas appear black. Enlarging a small photo cannot recover missing detail. The program does not preserve original metadata, embedded color profiles or high bit depth. Keep your original photos for archival use.

## Output and privacy

Each run with eligible files creates a directory under `results/` in the repository root. A typical run looks like this.

```text
results/
  20261215-143000-123456/
    0001_beach_4K.png
    0002_portrait_4K.png
    report.csv
```

The numeric prefix keeps duplicate filenames distinct. The script saves each original temporarily under `tmp/`, then removes the temporary working directory after processing that file. An interrupted run may leave partial files there. Nothing is uploaded or changed in Drive.

The CSV contains the original path, output name, oriented source width and height, fitted width and height, left and top padding in pixels, and a status. Successful rows say `ok`. Failed rows record the error type. Files excluded by extension have no report row.

**Protect the report as well as the photos.** Filenames may identify people or events. Git ignores results, temporary files, virtual environments and other unlisted paths. Inspect `git status` before committing and avoid putting real sharing links in tracked files.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Python is unavailable | Check `python --version` or `python3 --version`. On Windows you can also try `py -3.14 -m venv .venv`. |
| Missing PIL or gdown | Run the dependency installation step with the same virtual environment used to launch the program. |
| The link fails or opens a sign-in screen | Verify that it is a Google Drive folder link and that anonymous downloads are permitted. Access to individual files may differ. |
| No eligible files | Check the exact extensions. A JPG saved as `.jpeg` is excluded. |
| Only some files convert | Inspect the console and CSV. Check file access, download limits, corrupt files, unsupported frames and free disk space. |
| The same folder works intermittently | Google Drive can limit public downloads. Wait before retrying. A new run downloads the selected files again. |
| Codex cannot find the skill | Open the repository root and start a fresh session. Check that the hidden `.agents` folder was included. |

Exit code 0 means every selected file converted successfully. An empty selection or a failed conversion returns 1. Invalid command-line arguments can return 2. A folder listing error can stop the run before the CSV exists.

## Testing and development

Run the offline checks from the repository root. Tests create temporary synthetic images and need no Google Drive link.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B src/test_photos.py -v
```

The tests cover filtering, sample selection, invalid formats, rotation, scaling in both directions and black margins. To check a real folder, use a small sample and inspect the CSV and PNG dimensions.

| File | Purpose |
| --- | --- |
| [photos.py](src/photos.py) | Command-line interface, folder listing, downloads, resizing and reporting |
| [test_photos.py](src/test_photos.py) | Offline tests and helpers for verifying a completed run |
| [requirements.txt](requirements.txt) | Pinned Python dependencies, including Pillow and gdown |
| [SKILL.md](.agents/skills/cloud-photos-4k/SKILL.md) | Codex workflow instructions |
| [openai.yaml](.agents/skills/cloud-photos-4k/agents/openai.yaml) | Skill display name and example prompt |
| [.gitignore](.gitignore) | Allowlist for Python files in `src/`, skill metadata and project documentation |

## License

See the [GNU General Public License, version 3](LICENSE).
