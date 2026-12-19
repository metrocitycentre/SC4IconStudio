# Phase A — reference audit

## Preservation

The original v0.3.0 project remains untouched. `snapshot/SC4IconStudio-v0.3.0-reference.zip` contains its source, assets, documentation, tests and supporting source scripts. Build products and transient work files are excluded. The snapshot is a reference, never a runtime dependency. SHA-256 is recorded in `snapshot/SHA256.txt`.

## Windows and commands

| Surface | Reference behavior | Python destination |
|---|---|---|
| Main window | Native File and Help menus, sidebar, three tabs, four-state preview, output actions and status | `window.py` |
| Choose | Main menu and submenu, icon dropdown, live search, clear, all types, 15-item paged grid, selection | `window.py` |
| Import | Browse JPG/GIF/PNG, import, clear, trace, preserve colours, original and processed samples | Phase C |
| Generate | Menu/submenu, text, Generate, progress/cancel and error messages | Phase C |
| Settings | Output folder, browse, logging, Ollama install/update/reinstall with confirmation | Phase D |
| About | Logo, version/date, attribution, links, wordmark and hidden trigger | Phase D |
| Easter egg | Six embedded photos, random selection, borderless image-sized modal, click or key dismissal | Phase D |
| Report a Problem | Three stages, required title/description/email, diagnostics, screenshot, local export | Phase D |
| Menus | File Settings/Exit, Help Support/Report/About and disabled update command | Prototype menu and sidebar; production handlers Phase D |

The Win32 window procedure dispatches `WM_COMMAND` and notifications, resize, DPI changes, painting, owner drawing, shutdown, and worker completion messages. The dialog procedure handles modal actions and cancellation. See `source-functions.md` for function names and source lines. The original `app/src/main.c` contains the command IDs and dispatch cases. `support.c` contains report stage transitions, validation, screenshot and local delivery. No production reporting backend exists.

## Taxonomy and colours

The original `catalog.h` contains ordered Landscape, Zoning, Transportation, Utilities and Civic menus, their submenus, and icon IDs. `sprites.h` contains icon names and 44 × 44 two-byte coverage/shadow data. `assets/icons/catalog.json` preserves the extracted ordering and IDs. Main menu and submenu remain enabled with Show All Icon Types. Zoning Residential, Commercial and Industrial use distinct ring layers. The other menus use their designated main-menu ring.

## Rendering and PNG

`template.h` contains PSD-derived background and seven 176 × 44 RGBA ring layers. `main.c` composites shadow, glyph, then ring using integer alpha-over arithmetic. The four 44 × 44 cells are Disabled, Normal, Active and Highlighted. Disabled glyphs use muted RGB 145/148/157; the others use 247/248/250. The exported PNG is 176 × 44 RGBA with transparency. The Python compositor ports this arithmetic without smoothing. Previews use nearest-neighbour scaling.

The original filename slug accepts ASCII letters and digits, collapses other characters to hyphens, and trims trailing hyphens. Built-in names use menu–submenu–icon. Generated and imported names include the menu, submenu and Generated or Imported plus the text or source stem. Collisions append `-2`, `-3`, etc. Export naming and writing are deferred to Phase C.

## Import and tracing

`import.c` validates actual image formats and fits the source into an 80 × 80 region of an 88 × 88 sample. `trace.c` builds a mask, traces and rasterizes contours, retains holes and prepares a colour sprite for the optional colour output. `grid.c` and `tests/test-trace.c` provide library and trace behavior. The Phase A fixtures include a synthetic ring with a hole and both original traced and colour renders. The Python trace port is pending.

## Ollama

`ollama-service.c` detects the executable and service, starts or stops owned processes, checks and loads llama3.2:3b and reports state. `custom.c`, `stream.c`, `intent.h`, `plans.h` and `semantic.h` construct and interpret local generation requests, validate drawing instructions, and provide bounded fallback behavior. HTTP uses the loopback endpoint on port 11434. Worker messages update progress and support cancellation. PowerShell commands are in `psscripts.h` and the original prompts before changes. These are reference behavior only at this gate.

## Configuration, logging and errors

The original stores UTF-16 `settings.ini` and a log beside the executable. It persists the output folder and logging preference. `logging.c` records operational events and rotates/truncates old log content. Errors use status messages and dialogs, including invalid images, unavailable folders and AI failures. Phase C/D should migrate settings to a user-writable location and use structured redacted logging. The prototype does not yet persist settings or perform network calls.

## Easter egg

The six original embedded photos are copied unchanged to `assets/easter-egg/`. The About trigger is a small invisible region under the chainlink wordmark. The reference chooses an image randomly, constrains the modal to the screen, preserves aspect ratio, and dismisses on interaction. The assets are preserved; the Qt interaction and regression tests are scheduled for Phase D.

## Verification

`tools/make_reference.py` builds a test-only C harness from the preserved source and generates PNG fixtures. GCC is required only to regenerate them. The running Python app does not compile or call C. Tests compare decoded RGBA bytes for the first icon of each submenu and the three zoning palettes. The imported-source, traced and colour PNGs establish baselines for the later trace port. Regeneration uses the original C PNG encoder. Tests do not yet assert Python tracing, AI, or Windows packaging compatibility.
