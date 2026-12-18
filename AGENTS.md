# Development guidance

For every build, review import tracing quality against representative fixtures. Make a small measured improvement when evidence supports it. Preserve holes, thin strokes and colour fallback, and document any trade-offs. Run the contour tests and add regression fixtures for new failures. Avoid degrading a good trace to force a change.

Keep diagnostic data local until the user reviews and deliberately submits it. Never put credentials in logs or issue reports.

Update the documentation and version metadata with each release. Build from a clean checkout and test on Windows before public release.
