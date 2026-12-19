# SC4 Icon Studio — v0.4.0 visual prototype

Phase A audit and Phase B interactive PySide6 prototype. This is a separate Python project. The original C application is preserved in `app/` and `snapshot/` and is never loaded by the Python application.

## Run

Use standard 64-bit CPython 3.15 on Windows. From PowerShell in this folder run

```powershell
py -3.15 --version
py -3.15 -m venv .venv315
.\.venv315\Scripts\python.exe -m pip install --upgrade pip
.\.venv315\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv315\Scripts\python.exe run.py
```

The separate `.venv315` folder avoids reusing an environment created with another Python version. No activation or PowerShell execution-policy changes are needed. If `py` cannot find 3.15, run `py -0p` to list installed interpreters and use the full path to your 3.15 `python.exe` in the first two commands. Use the standard GIL-enabled build for the pinned Qt packages.

On Linux or macOS, run `python3.15 -m venv .venv315`, then `.venv315/bin/python -m pip install -r requirements.txt` and `.venv315/bin/python run.py`.

The dependencies are pinned in `requirements.txt`. This prototype uses PySide6 Essentials, which includes the Qt widgets, painting and SVG support it needs. The smaller package avoids installing unused Qt add-ons and WebEngine. If pip reports no matching distribution, check that Python is 64-bit and GIL-enabled, upgrade pip, and check availability of wheels for your platform. CPython 3.15.3 on Linux passed all 8 tests and rendered all seven interface captures with the pinned dependencies. Windows 11 has not yet been tested on 3.15.

Choose a menu and submenu, select an icon, search, or use Show All Icon Types and page through the library. The four-state preview uses the actual reference compositor. The Import and Generate tabs and dialogs are visual prototypes. Import browsing can display an image. Trace, generation, saving, settings persistence, and reporting submission are not implemented yet.

## Verify

```powershell
.\.venv315\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

Capture the visual prototype with `python run.py --capture screenshots`. For headless Linux, prefix the command with `QT_QPA_PLATFORM=offscreen`. Captures show Qt client areas at 1536 × 1024 for the main window. Windows native title bars are supplied by the OS.

## Project map

| Folder | Contents |
|---|---|
| `src/sc4studio/` | Qt window, theme, dialog prototypes, and pixel compositor |
| `assets/` | Extracted reference icon data, artwork, and six original Easter egg images |
| `snapshot/` | Recoverable v0.3.0 source and asset snapshot |
| `tests/` | Reference PNG fixtures and regression tests |
| `tools/` | Asset extraction and reference fixture generation |
| `docs/` | Source audit, compatibility notes, and next-phase plan |
| `screenshots/` | Actual Qt prototype captures |

## Approval gate

Review the screenshots and run the prototype before Phase C. The production Windows executable and Nuitka package are planned for Phase E. No Windows executable is included in this phase.

The decorative skyline is isolated from the supplied reference artwork. Editable skyline source art was not supplied. Please approve these decorative crops or provide preferred original artwork before the production visual pass.


## Visual refinement

The MCC chain-link Civic icon is in `assets/theme/mcc-studio-master.png` and `mcc-studio.ico`. Transparent PNGs are included at 16, 24, 32, 48, 64, 128 and 256 pixels. Regenerate with `python tools/make_app_icon.py`, or supply a different transparent badge with `--badge-image badge.png`.

The icon is used by Qt for application windows. A future Windows standalone build should pass `--windows-icon-from-ico=assets/theme/mcc-studio.ico` to Nuitka. No executable is built in Phase B.

Report stages are visual previews. Send Report remains disabled and no verification service is connected. The About wordmark retains its original artwork and its hidden trigger opens one of the six original photos.

The legacy Win32 source and its build tools remain in `app/` and `work/` for reference. The Python entry point is `run.py`.
