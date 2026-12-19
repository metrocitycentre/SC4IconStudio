# Approval and remaining phases

## Phase B delivered

A real Qt desktop prototype with a custom-painted Metropolitan background and controls, actual template pixels, functional library search, pagination and palette selection, and visual scaffolds for Import, Generate, Settings, About and the report wizard. The screenshots were captured from the running Qt application using the offscreen Linux platform. They do not include the Windows native title bar. The reference is 1536 × 1024, and the main client capture uses that size.

The header and sidebar skyline are decorative-only crops from the supplied mockup, feathered into the theme. They are not original editable skyline artwork. The studio icon, wordmark and Easter egg photos came from the reference project. Approve the visual direction and decorative crops before Phase C.

## Phase C

Port import tracing, export and filename handling, local Ollama detection/requests/cancellation, and validate against the captured fixtures. Add tests for image limits, alpha, colour preservation and failure cases. Keep all network operations off the GUI thread.

## Phase D

Implement persistent settings migration, structured redacted logs, the About Easter egg and its activation/size/dismissal tests, and the validated reporting wizard. Until a reviewed backend exists, use an explicitly local export. No credentials belong in the application.

## Phase E

Build a Nuitka standalone Windows x64 distribution on Windows, bundle assets and Qt plugins, add executable version/icon metadata, and test on a clean Windows 11 machine without Python or Qt. Test DPI scaling and native menus on Windows before releasing a ZIP. A compiled Windows artifact cannot be validated by the current Linux prototype environment.
