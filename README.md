# SC4 Icon Studio · v0.4.0

A portable Windows desktop studio for creating four-state SimCity 4 menu icons using Panda's Circle Template. Developed by The Regional Municipality of Metropolitan City Centre.

## Use the portable build

Download the Windows x64 artifact from the [Windows portable workflow](https://github.com/metrocitycentre/SC4IconStudio/actions/workflows/windows-portable.yml), extract the release ZIP and run **SC4 Icon Studio.exe**. Keep its entire directory together. Python and Qt are not required on the destination PC. Windows may warn about an unsigned executable.

## Workflows

- **Choose an Icon** filters the built-in library immediately. The first Submenu entry searches all submenus of that main menu. The separate Show All Icon Types checkbox searches the entire built-in library while retaining the selected colour palette. Search also queries Iconify after a short delay. Results are paginated 15 at a time. The type dropdown remains a curated built-in list.
- **Import an Icon** accepts PNG, JPG and GIF. Import and trace the image, optionally retaining sampled colours. The built-in library and import work without internet access.
- **Generate an Icon** sends a short description and menu context to the selected online image provider. A returned image is converted into a transparent silhouette. Each request can produce a different result. Cancel from the progress dialog; an already submitted remote request may still be processed or charged.
- **Save PNG** exports the displayed four-state strip, 176 × 44 pixels. The output folder is configurable in Settings. Iconify exports also include attribution metadata and a companion attribution text file.

## Online AI and connectivity

Open **Settings → Online AI**. Pollinations is the default. Classic uses the public image endpoint without a key and is subject to service availability and a shared per-IP limit of one image per 45 seconds. The application also offers Pollinations authenticated access with your own key. Provider terms, quotas and prices can change. The connection check checks the model catalog or authenticated account endpoint; it cannot guarantee that a subsequent generation will succeed. Use **Test connection** to retry. No developer key is bundled and no other provider is silently substituted.

For a custom service, select **Custom API**, enter its HTTPS endpoint and optionally a bearer token. HTTP is permitted only for loopback testing. The endpoint must support:

- `HEAD` on the configured URL for availability checks, returning a successful status.
- `POST` to the same URL with JSON `{"prompt":"...","width":512,"height":512}`.
- A PNG, JPEG or other Pillow-supported image as the response body, up to 12 MiB. Do not return a JSON image URL.
- If configured, `Authorization: Bearer <token>`. Redirects are rejected to protect credentials.

Windows stores supplied credentials in Windows Credential Manager, separately per provider or custom endpoint. On non-Windows development systems credentials are held only for the current process. Never put credentials in the endpoint URL. Generation prompts are sent to the selected service; the Classic URL contains the prompt. Avoid private information. Iconify search terms are sent to Iconify. Service checks are independent and a failure does not establish that the whole internet is offline.

Iconify results are limited to selected permissive licenses, and unsupported or multicolour SVGs are excluded. Collection, author, source and license information is included with online exports. Check the applicable license before redistribution. Search and SVG data are cached locally with expiration and size limits.

## Logs and settings

Enable logging in Settings. Logs are written to `Logs` beside the executable when writable, otherwise to the user application-data directory. Settings shows the active location. Logs rotate daily with 30-day retention. They record operation types, status and errors without credentials or full prompts. Settings and the bounded online cache live in the user's application-data directory. Set `SC4_STUDIO_HOME` to isolate development data.

The Report a Problem wizard retains its diagnostic and review features. Live submission requires a separately configured service and verification. See [reporting deployment](reporting-worker/README.md). No live GitHub submission is implied.

## Run locally

Use 64-bit CPython 3.15 with the standard GIL. In PowerShell from the project directory:

```powershell
py -3.15 -m venv .venv315
.\.venv315\Scripts\python.exe -m pip install --upgrade pip
.\.venv315\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv315\Scripts\python.exe run.py
```

If the launcher cannot find 3.15, use `py -0p` to locate your interpreter. On Linux or macOS use `python3.15 -m venv .venv315` and `.venv315/bin/python`.

## Test and build

```powershell
.\.venv315\Scripts\python.exe -m unittest discover -s tests -v
.\.venv315\Scripts\python.exe -m pip install -r requirements-build.txt
.\packaging\build-windows.ps1
```

Nuitka produces a standalone directory in `build/run.dist`. The [Windows portable workflow](.github/workflows/windows-portable.yml) builds, smoke-tests and packages it on Windows x64. A supported C compiler is needed for building only. Keep the entire output directory together.

Use `python run.py --capture screenshots/final` for interface captures. On headless Linux set `QT_QPA_PLATFORM=offscreen`. Native title bars depend on the operating system.

## Project structure

| Directory | Purpose |
|---|---|
| `src/sc4studio` | Qt interface, rendering, tracing, online services and reporting |
| `assets` | Bundled icon data, original photos and theme artwork |
| `snapshot` | Preserved original application reference |
| `reporting-worker` | Undeployed Cloudflare Worker and loopback mock |
| `tests` | Reference, UI and workflow tests |
| `screenshots/final` | Qt interface captures |
| `packaging` | Windows standalone build instructions |

The original source and authoritative artwork remain preserved. The Python application has no dependency on the legacy C executable.
