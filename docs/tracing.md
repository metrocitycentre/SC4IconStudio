# Importing and tracing

Use a simple, high-contrast silhouette with a transparent or uniform background. Small details and photographs may lose clarity when reduced to a 28-pixel artwork area.

The local tracer estimates the border colour, adapts its foreground threshold to border variation, removes tiny isolated components, traces closed contours and renders with supersampling. Enclosed holes are preserved. Review the result in all four states. Try a cleaner source or Keep imported colours if the outline is unsuitable.

## Continuous improvement

Each build should review the tracer against representative fixtures. Record meaningful changes and retain tests for holes, empty inputs, thin strokes, noise and colour fallback. Avoid claiming an improvement without checking for regressions.
