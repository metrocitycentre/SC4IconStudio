# Generating an icon

Choose the main menu and submenu, then describe a recognizable object in three or four words. For example, use “pool hall” with Civic and “swimming pool” with a water or parks context. Avoid specific landmarks, long descriptions and text inside the icon. Generate again to try another composition.

## How it works

The local Ollama model receives the prompt and menu context. For recognized subjects, the model selects among subject-specific vector compositions. If planning fails or exceeds 12 seconds, a local composition is used. Other prompts ask the model to draw a compact sequence of vector primitives, validated and rendered locally. The request has a 42-second time limit. The app can cancel requests from the progress dialog.

The renderer produces white silhouettes and shadows over the selected PSD palette. Residential, commercial and industrial zoning use green, blue and yellow variants of the shared zoning ring. Model output can still be inaccurate, especially for unfamiliar prompts. The time limit excludes startup and local rendering.

## Verification

Run `gcc -O2 tests/test-intent.c -o /tmp/test-intent && /tmp/test-intent` for subject and raster regression checks. These checks do not measure real model accuracy. For a release, test at least ten varied prompts on Windows with Ollama, record elapsed time from Generate to preview, and visually judge whether each result matches the prompt. A success requires a matching icon in under 60 seconds. Record failures and slow results separately. More than 95% requires all ten in a ten-request sample.
