# v0.4.0 RC validation

## Source checks

48 automated tests passed on Linux with Qt offscreen. Coverage includes the four reported Iconify SVG identifiers, safe and unsafe SVGs, bounded verification and refill, stale search protection, stable geometry for 1/5/25/26 results, palette compatibility, foreground brightness, import/trace/export, single-image generation modes, cooldown, dialogs, settings and provider failures. A live Iconify search and SVG downloads also succeeded during development. Generation tests use a local HTTP service or a mock.

Source screenshots are in [screenshots/rc-consolidated](../screenshots/rc-consolidated).

## Windows validation

The Windows portable workflow builds with Nuitka, copies the standalone directory outside the workspace and runs smoke tests at Qt scale factors 1, 1.25 and 1.5. Its artifact contains the portable ZIP. Consult the run for the actual build outcome.

## Limitations

Physical Windows DPI inspection and comparison with the running game remain manual acceptance checks. Live authenticated generation requires provider credentials. Online availability and quotas can change. Qt SVG can differ from browsers for complex masks and clipping. The Draw workspace is a scene foundation, with drawing and export controls explicitly deferred. Live reporting requires a configured backend.


## Drawing editor pass

Source tests exercise tool gestures, selection, path edits, transforms, undo/redo, visibility, palette rendering, project save/open and invalid files, SVG and PNG import, and shared PNG export. The standalone smoke test also creates, saves, reopens and exports a drawing. Qt offscreen tests do not replace native display or real-game acceptance checks.

Known limitations include basic SVG import only, no text tool, no gradients or external SVG references, and conservative circular clipping in the existing SC4 compositor. PNG tracing produces a simplified vector silhouette. The inspector scrolls at compact window sizes.
