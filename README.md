# cloud-photos-4K

Turn a shared Google Drive folder into a **3840 x 2160 MP4 slideshow** and individual 4K PNG photos for a video timeline, slideshow or 4K display. Each photo stays upright and keeps its proportions. The script scales the whole picture to fit and centers it on black.

You can run the Python program directly or ask Codex to run it with the included `$cloud-photos-4k` skill. Both use the same code. The skill ID uses lowercase letters because Codex requires them.

**Already working in another folder?** [Add the skill to an existing Codex project](#add-the-skill-to-an-existing-codex-project) and keep using that project.

## Generate a 4K video and set the photo duration

Every Drive run creates a video by default. Omit `--seconds` for **3 seconds per photo** or supply one positive duration for all photos in the video. With 12 photos, the default gives 36 seconds and `--seconds 2.5` gives 30 seconds. The MP4 uses H.264 at 30 frames per second, with straight cuts and no sound. Each photo keeps its black padding. Custom durations round to the nearest frame, with a minimum of one frame per photo.

For a first installation, follow [the setup steps](#install-the-skill-in-codex-on-windows) below. If you already installed the previous version, update the project files first (use `git pull --ff-only` for a Git clone), then run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` inside the converter folder to add PyAV. It provides the video encoder in the tested Windows environment.

Select the skill in Codex and replace the example link in this prompt with your folder link.

```text
Make a 4K slideshow from this Google Drive folder. Show each photo
for 2.5 seconds. https://drive.google.com/drive/folders/FOLDER_ID
```

For direct use in PowerShell, run one of these commands after setup. The first two prompt for a Drive link and select up to 12 photos. The third uses a previous results folder without downloading photos again. Replace RUN_FOLDER with the actual directory name.

```powershell
.\.venv\Scripts\python.exe src/photos.py --sample 12
.\.venv\Scripts\python.exe src/photos.py --sample 12 --seconds 2.5
.\.venv\Scripts\python.exe src/slideshow.py "results/RUN_FOLDER" --seconds 5
```

Drive runs save `slideshow.mp4` beside the PNGs. The video uses successful conversions in report order. An existing-folder run sorts numbered `*_4K.png` files by index and saves a separate file such as `slideshow-5s.mp4`. It refuses to overwrite an existing video. To get just the images and report from Drive, use `--photos-only`.

## Install the skill in Codex on Windows

**[Download the project ZIP](https://github.com/petrur/cloud-photos-4K/archive/refs/heads/main.zip)** and extract it under **Documents**. You can use any folder you can write to. Keep the whole project together because the skill runs Python files from the same project.

This is a **project skill**. Opening the correct folder in Codex makes the skill available in that project. You do not need Git, a global installation or a separate skill installer. If you already have the full project, skip to step 2.

### 1. Download and extract the project

1. Install [Python for Windows](https://www.python.org/downloads/windows/) if needed. The converter was tested with Python 3.14.2. Install the [Codex desktop app](https://developers.openai.com/codex/app/) if you plan to use the skill.
2. Use the ZIP link above or go to [the repository](https://github.com/petrur/cloud-photos-4K) and click **Code > Download ZIP**. Your browser usually saves the ZIP in **Downloads**.
3. In File Explorer, right-click the ZIP, select **Extract All**, and choose **Documents** as the destination.
4. Open the extracted folder, usually named `cloud-photos-4K-main`. If you see another folder with the same name inside it, open that one too. Find the folder where you can see **README.md**, **requirements.txt** and **src** together. You can rename this folder to `cloud-photos-4K` before setup.

Here is an example of the layout after extraction and renaming. In File Explorer, **View > Show > Hidden items** can help you find `.agents`.

```text
Documents/
  cloud-photos-4K/              <-- Open this folder in Codex
    .agents/
      skills/
        cloud-photos-4k/
          SKILL.md
          agents/
            openai.yaml
    src/
      photos.py
      test_photos.py
    requirements.txt
    README.md
```

### 2. Open the project in Codex

In the Codex desktop app, add a local project and select the folder containing `requirements.txt` and `src`. Start a new chat in that project. For example, select `Documents\cloud-photos-4K` if you followed the layout above.

[Codex looks for project skills](https://developers.openai.com/codex/skills/) in `.agents/skills` in the working directory and its ancestors. Opening **Documents** alone will not discover a skill in a child project. Copying only `SKILL.md` into a personal skills folder also leaves the Python converter behind.

### 3. Verify the skill and set up Python

Paste this into the project chat. This checks the installation without downloading any photos.

```text
Use $cloud-photos-4k for an installation check only. Confirm you can find
.agents/skills/cloud-photos-4k/SKILL.md and src/photos.py in this project.
Create .venv if missing, install requirements.txt there, and run
src/test_photos.py -v using that environment. Do not access Google Drive.
```

Codex may request permission to download Python dependencies. A successful setup creates a local `.venv` folder and the tests finish with **OK**. If Codex cannot find the skill, confirm the folder layout above, restart Codex and open a fresh chat in the same project.

### 4. Convert three photos

In Google Drive, open the photo folder and choose **Share > Copy link**. Replace the example URL below with the complete link. Use a folder you have permission to download. The converter needs access without signing in. Check the link in a private browser window. Keep sensitive photos private if anonymous access is inappropriate.

```text
Use $cloud-photos-4k to convert a sample of 3 photos from
https://drive.google.com/drive/folders/FOLDER_ID
Show me the results folder and report any failures.
```

Open **results** inside the same project folder. The newest run contains up to three PNGs, a `report.csv` and a `slideshow.mp4` if any photos succeeded. A successful run with three eligible photos prints `3 converted, 0 failed.` Check the images before asking Codex to process the whole folder, including its subfolders. Each run creates a separate directory.

## Add the skill to an existing Codex project

Suppose you normally open **My Video Project** in Codex and want to convert photos without switching projects. [Codex searches for skills](https://developers.openai.com/codex/skills/) in the current folder and its ancestors up to the repository root. It does not search every project inside that folder.

On Windows, a **directory junction** lets your existing project point to the skill inside the downloaded package. You maintain one copy of the converter and its Python environment. The link applies only to the project where you create it.

### 1. Put the converter in your project

[Download the ZIP](https://github.com/petrur/cloud-photos-4K/archive/refs/heads/main.zip) and extract it inside your existing project. Rename the folder containing `requirements.txt` to `cloud-photos-4K` before setting up Python. If the package is already there, use it as it is.

```text
My Video Project/                      Open this folder in Codex
  cloud-photos-4K/                     Keep the complete package here
    .agents/skills/cloud-photos-4k/    The link will point here
    src/
    requirements.txt
  .agents/skills/cloud-photos-4k/      The junction you create in step 2
```

If you keep your project in Git, check its own ignore rules before committing. A junction is local to your machine. Each collaborator should create their own link.

### 2. Create the link once

**Option A. Ask Codex to do it.** Open your existing project in Codex and paste this request into a new chat. You can use this prompt before the skill appears in the picker.

```text
In the current Windows project, find the cloud-photos-4K folder.
Verify that it contains src/photos.py, requirements.txt and
.agents/skills/cloud-photos-4k/SKILL.md. Create a Windows directory
junction at .agents/skills/cloud-photos-4k in the current project
pointing to the package's .agents/skills/cloud-photos-4k directory.
Create missing parent directories. Leave any existing link or folder
intact. Verify the target and confirm that SKILL.md is readable.
```

**Option B. Use PowerShell yourself.** If you used option A, skip to step 3. In File Explorer, open **My Video Project** (the folder you normally open in Codex). Click the address bar, type `powershell` and press Enter. Paste the entire block. It uses your current directory, so paths with spaces work without editing the project name.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $project = (Get-Location).Path
    $package = Join-Path $project 'cloud-photos-4K'
    $target = Join-Path $package '.agents\skills\cloud-photos-4k'
    $skills = Join-Path $project '.agents\skills'
    $link = Join-Path $skills 'cloud-photos-4k'

    foreach ($file in @('src\photos.py', 'requirements.txt', '.agents\skills\cloud-photos-4k\SKILL.md')) {
        if (-not (Test-Path -LiteralPath (Join-Path $package $file) -PathType Leaf)) {
            throw "Missing $file under $package. Check the extraction folder."
        }
    }
    [System.IO.Directory]::CreateDirectory($skills) | Out-Null
    $item = Get-Item -LiteralPath $link -Force -ErrorAction SilentlyContinue
    if ($null -eq $item) {
        $item = New-Item -ItemType Junction -Path $link -Target $target
    }
    if ($item.LinkType -ne 'Junction' -or $item.Target -notcontains $target) {
        throw "An existing entry at $link points elsewhere. Nothing was replaced."
    }
    Get-Item -LiteralPath (Join-Path $link 'SKILL.md') | Select-Object FullName
    $item | Format-List LinkType, Target
}
```

Check for `LinkType : Junction` and a target ending in `cloud-photos-4K\.agents\skills\cloud-photos-4k`. If you used a different package folder name, change only the `$package` line to match. Moving the package later can break the link.

### 3. Verify and run the skill

Start a fresh chat in **My Video Project**. In the desktop app, type `@` and search for `cloud-photos-4k`. In the Codex CLI or IDE extension, type `$` or run `/skills`. If the skill is missing, restart Codex and confirm that you opened the folder containing the junction.

Select the skill and try this check before downloading any photos.

```text
Check cloud-photos-4k without accessing Google Drive. Resolve the junction
and work inside the cloud-photos-4K package. Create .venv there if needed,
install requirements.txt in that environment and run src/test_photos.py -v.
Report the test result and the package path.
```

Once the tests finish with **OK**, select the skill again and ask it to convert three photos from your Google Drive folder link. Look in **My Video Project\cloud-photos-4K\results** for the PNGs and CSV report.

## Run with Python directly

You can also run the converter without Codex. The project currently supports Google Drive folders accessible by link, without browser cookies or an API key. Allow space for every output PNG and one temporary download. A PNG can be larger than the original JPG.

### 1. Open a terminal in the project folder

If you extracted the ZIP, open the folder containing `requirements.txt`. On Windows, click the File Explorer address bar, type `powershell` and press Enter. Skip the clone commands below.

If you prefer Git, open a terminal in the directory where you want the project to live, such as Documents. These commands create and enter a new `cloud-photos-4K` folder there.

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
| `--seconds 2.5` | Set a positive duration per photo. Defaults to 3 seconds. |
| `--photos-only` | Skip MP4 creation. Omit `--seconds` when using this switch. |
| `--help` | Print usage without contacting Google Drive. |

Sampling lists the folder before downloading the selected photos. It does not choose by orientation or randomly. Subsequent runs create separate directories, even if the input is unchanged.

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
    slideshow.mp4
    report.csv
```

The numeric prefix keeps duplicate filenames distinct. The script saves each original temporarily under `tmp/`, then removes the temporary working directory after processing that file. An interrupted run may leave partial files there. Nothing is uploaded or changed in Drive.

The CSV contains the original path, output name, oriented source width and height, fitted width and height, left and top padding in pixels, and a status. Successful rows say `ok`. Failed rows record the error type. Files excluded by extension have no report row.

**Protect the report as well as the photos.** Filenames may identify people or events. Git ignores results, temporary files, virtual environments and other unlisted paths. Inspect `git status` before committing and avoid putting real sharing links in tracked files.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Python is unavailable | Check `python --version` or `python3 --version`. On Windows you can also try `py -3.14 -m venv .venv`. |
| Missing av, PIL or gdown | Run the dependency installation step with the same virtual environment used to launch the program. |
| The link fails or opens a sign-in screen | Verify that it is a Google Drive folder link and that anonymous downloads are permitted. Access to individual files may differ. |
| No eligible files | Check the exact extensions. A JPG saved as `.jpeg` is excluded. |
| Only some files convert | Inspect the console and CSV. Check file access, download limits, corrupt files, unsupported frames and free disk space. |
| The same folder works intermittently | Google Drive can limit public downloads. Wait before retrying. A new run downloads the selected files again. |
| Codex cannot find the skill | Open the converter folder or [link the skill to your existing project](#add-the-skill-to-an-existing-codex-project). Restart Codex if needed. |

Exit code 0 means all requested outputs succeeded. A video encoding failure returns 1 and leaves the converted PNGs available. An empty selection or a failed conversion returns 1. Invalid command-line arguments can return 2. A folder listing error can stop the run before the CSV exists.

## Testing and development

Run the offline checks from the repository root. Tests create temporary synthetic images and need no Google Drive link.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B src/test_photos.py -v
```

The tests cover filtering, sample selection, invalid formats, rotation, scaling in both directions black margins, video timing, frame order and image-only mode. To check a real folder, use a small sample and inspect the CSV and PNG dimensions.

| File | Purpose |
| --- | --- |
| [photos.py](src/photos.py) | Command-line interface, folder listing, downloads, resizing and reporting |
| [slideshow.py](src/slideshow.py) | MP4 encoding and reuse of existing 4K photos |
| [test_photos.py](src/test_photos.py) | Offline tests and helpers for verifying a completed run |
| [requirements.txt](requirements.txt) | Pinned Python dependencies, including Pillow, gdown and PyAV |
| [SKILL.md](.agents/skills/cloud-photos-4k/SKILL.md) | Codex workflow instructions |
| [openai.yaml](.agents/skills/cloud-photos-4k/agents/openai.yaml) | Skill display name and example prompt |
| [.gitignore](.gitignore) | Allowlist for Python files in `src/`, skill metadata and project documentation |

## License

See the [GNU General Public License, version 3](LICENSE).
