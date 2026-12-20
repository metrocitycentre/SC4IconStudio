# v0.4.0 RC — validation

This pass removes submenu controls, loads Iconify thumbnails asynchronously, normalizes safe monochrome SVGs, and updates the shared palette and foreground rendering. The four-state and compact interactive game previews are displayed together.

## Automated checks

Run `python -m unittest discover -s tests -v` with `QT_QPA_PLATFORM=offscreen` and `SC4_OFFLINE_TEST=1`. Tests cover SVG documents, fragments, transformations, clipping and unsafe content, asynchronous thumbnail loading, palette changes, foreground brightness, interactive preview, help, cooldown, import/trace/export, settings, dialogs, and provider error handling. Existing reference fixtures are compared for the unchanged states. Normal foreground brightness is intentionally changed.

The Windows portable workflow builds with Nuitka, copies the standalone directory outside the workspace, and runs its smoke test at Qt scale factors 1, 1.25 and 1.5. The workflow artifact contains the portable ZIP.

## Limitations

Offscreen Qt scaling is an automated approximation of Windows DPI scaling. Native display inspection, SC4 in-game comparison, and live authenticated custom-provider testing require the corresponding environment and credentials. SVG support intentionally rejects external references, scripts and multicolour artwork. Qt SVG support for complex masks and clipping can differ from a browser. The game panel is an approximation of the original UI. Online services can change or be rate limited.
