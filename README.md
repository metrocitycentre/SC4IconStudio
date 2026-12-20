# SC4 Icon Studio v0.4.0 RC

A portable Windows x64 desktop application for creating Maxis-inspired four-state SimCity 4 menu icons using Panda's Circle Template. Developed by The Regional Municipality of Metropolitan City Centre.

This is a release candidate for user acceptance testing.

## Windows portable build

Download **SC4IconStudio-v0.4.0-RC-Windows-x64** from the [Windows portable workflow](https://github.com/metrocitycentre/SC4IconStudio/actions/workflows/windows-portable.yml). Open the latest successful run and download its artifact. Extract the artifact, then the contained ZIP. Keep the entire extracted directory together and run **SC4 Icon Studio.exe**. No Python, Qt, installer or administrator access is required. Windows may warn about an unsigned executable.

## Using the studio

1. Select a Main Menu. Residential, Commercial and Industrial have separate palette entries. The menu changes the palette while preserving the selected artwork.
2. Search by typing in the search field or select a built-in icon. Use Previous and Next to change pages. Include Online Results adds Iconify matches when the service is available. Search terms are sent to Iconify. The preference is saved and the service is rechecked periodically.
3. Select an icon. The Four-State Preview and compact In-Game Preview appear together. Hover or press the game icon to inspect its state. The game view is a visual approximation. Iconify collection licensing is described in About and in the export attribution file.
4. Save PNG exports a transparent 176 × 44 strip. Iconify exports have a separate attribution file. Check the original license before redistribution. Unknown licenses are explicitly identified.
5. Import accepts PNG, JPG and GIF. Import and trace, optionally keeping sampled colours. Built-in search and import work offline.

## Online generation

Choose Pollinations or a custom provider in Settings. Each Generate click sends **one request**. Select from up to three returned or separately requested candidates. Classic Pollinations has a shared per-IP cooldown of approximately 45 seconds. An already submitted request may continue or incur charges after cancellation. No shared key is included.

Custom endpoints must use HTTPS, except loopback HTTP for testing. HEAD on the endpoint checks availability. POST sends JSON with `prompt`, `width` and `height`. Return a raw image, or JSON `{"images":["BASE64_IMAGE", ...]}` containing one to three images from that single request. Responses are limited to 12 MiB. Optional bearer credentials are stored in Windows Credential Manager. Redirects are rejected. Do not put secrets in URLs or prompts.

## Diagnostics and settings

Settings, cached Iconify data and rotating logs live in the user's application-data directory. Settings includes an Open Logs button. Logs retain up to 30 daily backups and exclude credentials and prompt bodies. Set `SC4_STUDIO_HOME` to isolate development data. Reporting retains its existing configured-service requirements; live email and GitHub submission require the separate reporting backend.

## Run and build locally

Use 64-bit CPython 3.15 with the standard GIL:

```powershell
py -3.15 -m venv .venv315
.\.venv315\Scripts\python.exe -m pip install --upgrade pip
.\.venv315\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv315\Scripts\python.exe run.py
.\.venv315\Scripts\python.exe -m unittest discover -s tests -v
.\.venv315\Scripts\python.exe -m pip install -r requirements-build.txt
.\packaging\build-windows.ps1
```

Nuitka creates `build/run.dist/`. Keep the complete directory. The Windows workflow tests the copied standalone executable at 100%, 125% and 150% Qt scaling. Native Windows display and hardware testing remains part of user acceptance.

See [RC validation](docs/RC-VALIDATION.md) for coverage and limitations. Source references and original artwork remain preserved in the repository.
