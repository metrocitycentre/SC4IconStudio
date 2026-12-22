# SC4 Icon Studio v0.4.0 RC

A portable Windows x64 desktop application for creating Maxis-inspired four-state SimCity 4 menu icons using Panda's Circle Template. Developed by The Regional Municipality of Metropolitan City Centre.

This is a release candidate for user acceptance testing.

## Windows portable build

Download **SC4-Icon-Studio-v0.4.0-RC-EXE** from the [Windows portable workflow](https://github.com/metrocitycentre/SC4IconStudio/actions/workflows/windows-portable.yml). Extract the GitHub artifact and run **SC4 Icon Studio.exe**. The Windows ZIP also contains the single EXE and user guide. No Python, Qt, installer or administrator access is required. Windows may warn about an unsigned executable.

## Using the studio

1. Select a Main Menu. Zoning uses the default residential palette. The original commercial and industrial palette definitions remain available in the renderer. The menu changes the palette while preserving the selected artwork.
2. Search by typing in the search field or select a built-in icon. Use Previous and Next to change pages of 25 verified results. Online results are checked in the background, and unverified counts are shown separately. Include Online Results adds Iconify matches when the service is available. Search terms are sent to Iconify. The preference is saved and the service is rechecked periodically.
3. Select an icon. The Four-State Preview and compact In-Game Preview appear together. Hover or press the game icon to inspect its state. The game view is a visual approximation. Iconify collection licensing is described in About and in the export attribution file.
4. Save PNG exports a transparent 176 × 44 strip. Iconify exports have a separate attribution file. Check the original license before redistribution. Unknown licenses are explicitly identified.
5. Import accepts PNG, JPG and GIF. Import and trace, optionally keeping sampled colours. Built-in search and import work offline.
6. Draw opens a Qt scene workspace foundation. Drawing tools and export are planned for a later release. The grid is functional.

## Online generation

Choose Pollinations or a custom provider in Settings. Each Generate click sends **one request**. Only the first returned image is used. Select Original / Colour or Traced / Silhouette to change the shared preview without another request. The application enforces a 45-second cooldown for generation requests. An already submitted request may continue or incur charges after cancellation. No shared key is included.

Custom endpoints must use HTTPS, except loopback HTTP for testing. HEAD on the endpoint checks availability. POST sends JSON with `prompt`, `width` and `height`. Return a raw image, or JSON `{"images":["BASE64_IMAGE", ...]}` containing at least one image from that single request. Responses are limited to 12 MiB. Optional bearer credentials are stored in Windows Credential Manager. Redirects are rejected. Do not put secrets in URLs or prompts.

## Diagnostics and settings

Settings, cached Iconify data and rotating logs live in the user's application-data directory. Settings includes an Open Logs button. Logs retain up to 30 daily backups and exclude credentials and prompt bodies. Set `SC4_STUDIO_HOME` to isolate development data. Central desktop reporting is disabled pending the backend protocol. See [Central reporting](docs/CENTRAL-REPORTING.md) for the proposed contract and activation requirements.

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

Nuitka creates a single bundled executable that extracts its runtime to a temporary directory at launch. The Windows workflow tests the packaged executable at 100%, 125% and 150% Qt scaling. Native Windows display and hardware testing remains part of user acceptance.

See [RC validation](docs/RC-VALIDATION.md) for coverage and limitations. Source references and original artwork remain preserved in the repository.

## SVG compatibility

Iconify artwork is checked before it becomes selectable. Search verification uses at most four concurrent downloads and at most 60 results per query. Unsupported or failed artwork is excluded. Local cached SVGs are retried by the renderer on subsequent searches. Collection attribution is included with exports. Qt SVG may render complex masks and clipping differently from browsers.


## Draw an Icon

The Draw tab uses an editable 256 × 256 Qt vector document. Choose a tool and drag for rectangles, ellipses, lines and pencil strokes. Click vertices for polygons and pen paths. Drag a pen anchor to curve a segment. Press Enter or double-click to finish, or Shift+Enter to close a pen path. Escape cancels the current gesture. Select objects with Shift-click or a selection rectangle. Drag cyan handles to resize or the amber handle to rotate. Nodes edits path points and Bézier controls.

The Properties panel scrolls on smaller windows. Use the Objects list to toggle visibility, and its context menu to lock or unlock objects. The drawing file menu creates, opens and saves versioned .sc4draw JSON projects and imports SVG shapes or locked PNG references. Right-click a PNG reference to trace it. References are excluded from icon export. SVG import supports basic shapes and paths, transforms and solid paints. Unsupported elements and external references are rejected.

The grid is 16 units. Snap is initially off, and Alt temporarily bypasses it. Use the wheel to zoom, middle-drag or Space-drag to pan, and Fit canvas to reset the view. Fit icon centres visible artwork within the circular guide. Preserve colours switches the shared preview between colour and silhouette. The actual-size toggle displays the 44-pixel state tile. Save PNG uses the existing four-state compositor and output folder.

Drawing shortcuts include Ctrl+Z, Ctrl+Y, Ctrl+Shift+Z, Ctrl+C, Ctrl+V, Ctrl+D, Ctrl+A, Delete and Ctrl+S. Project files contain bounded geometry and embedded PNG references. Keep a backup of editable projects before sharing.
