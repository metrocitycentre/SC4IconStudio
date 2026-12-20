# SC4 Icon Studio 0.4.0

A portable PySide6 desktop application for creating four-state, Maxis-inspired SimCity 4 menu icons. Developed by The Regional Municipality of Metropolitan City Centre.

## Run locally

Use 64-bit CPython 3.15 with the standard GIL. In PowerShell, from the project directory:

```powershell
py -3.15 -m venv .venv315
.\.venv315\Scripts\python.exe -m pip install --upgrade pip
.\.venv315\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv315\Scripts\python.exe run.py
```

If the launcher cannot find 3.15, use `py -0p` to locate your installed interpreter. On Linux or macOS use `python3.15 -m venv .venv315` and `.venv315/bin/python` in place of the Windows interpreter path.

## Workflows

- **Choose an Icon** filters the bundled library by menu, submenu and search. Show All Icon Types preserves the selected palette. Each page holds 15 icons.
- **Import an Icon** accepts PNG, JPG and GIF. Import, then trace the silhouette. Keep Imported Colours preserves sampled colours in the output.
- **Generate an Icon** uses the local Ollama API and the model configured in Settings. Install Ollama and pull the model, for example `ollama pull llama3.2:3b`. Choose and Import work without Ollama.
- **Save PNG** exports the actual four-state strip, 176 × 44 pixels, to the output folder in Settings. Existing files are kept.

Settings and optional rotating logs live in the user's configuration directory. Settings can be isolated for testing with `SC4_STUDIO_HOME`. The hidden About trigger opens one of the six original images.

## Test and build

```powershell
.\.venv315\Scripts\python.exe -m unittest discover -s tests -v
.\.venv315\Scripts\python.exe -m pip install -r requirements-build.txt
.\packaging\build-windows.ps1
```

The standalone executable is placed in `build/run.dist/`. Keep the entire directory together. The Windows portable workflow builds and smoke-tests it on a Windows x64 runner and uploads a ZIP artifact. No Python installation is needed on the destination machine. Windows may display a SmartScreen warning for an unsigned executable.

Use `python run.py --capture screenshots/final` for interface captures. On headless Linux set `QT_QPA_PLATFORM=offscreen`. Native title bars depend on the operating system.

## Reporting

The report wizard supports optional diagnostics, log previews, screenshots and selected attachments. It never embeds a GitHub credential. Submission requires a configured reporting service, browser verification and email confirmation. See [reporting deployment](reporting-worker/README.md) for the local mock and deployment requirements. The service is not deployed by this project.

## Project structure

| Directory | Purpose |
|---|---|
| `src/sc4studio` | Qt interface, compositor, tracing, Ollama and reporting client |
| `assets` | Bundled icon data, original photos and theme artwork |
| `snapshot` | Preserved original application reference |
| `reporting-worker` | Undeployed Cloudflare Worker and loopback mock |
| `tests` | Reference, UI and workflow tests |
| `screenshots/final` | Qt interface captures |
| `packaging` | Windows standalone build instructions |

The original source and authoritative artwork remain preserved. The Python application has no dependency on the legacy C executable.
