# v0.4.0 release candidate validation

## Changes

- Responsive Qt layout, unified searchable icon selector, 20-card pages, connected tabs and full-height proportional skyline.
- Zoning categories retain the original residential, commercial and industrial palette values. Wealth selections do not change the palette.
- Four-state and interactive game previews share the rendered output. Generation retains raw candidates and processes only selected images.
- Iconify metadata is cached with source and license information. Exported attribution is separate from the PNG.
- Shared status and activity indicators, contextual help, application-data logs and compact About dialog.

## Verification

The automated suite covers the original pixel fixtures, all category mappings, search and pagination, stale results, offline preference, import/export, candidate selection, simulated provider failures and cooldown, status priority, dialogs and Easter egg dismissal.

A live Iconify search and SVG conversion and an anonymous Pollinations Classic generation were exercised in the development environment. The Windows workflow runs tests with Python 3.15, builds a standalone executable and smoke-tests a copy outside the workspace at three Qt scale factors with Python removed from PATH.

## Limitations

Qt scale factors and offscreen tests do not replace interactive Windows 11 display testing. Authenticated providers and Windows Credential Manager require user credentials and a Windows session. The game preview is a visual approximation and should be checked in SimCity 4. The reporting service requires separate configuration. Provider availability and rate limits can change.
