# SC4 Icon Studio

A lightweight Windows desktop tool with the Metropolitan Theme for creating SimCity 4 menu icons in the Maxis-inspired four-state style. Developed by Metro City Centre, using Panda's Circle Template as the visual reference.

## Get started

1. Download and extract the Windows x64 package from the repository's Releases page when a release is available.
2. Run **SC4 Icon Studio.exe** from a writable folder. The executable is currently unsigned.
3. Choose a built-in icon, import an image, or generate an icon using local Ollama. Preview the four states and select **Save PNG**.

Ollama must be running with llama3.2:3b loaded before the Generate and Import tabs become available. Install it through **File → Settings**, then pull `llama3.2:3b` in PowerShell if needed. Built-in icons work without Ollama.

## Metropolitan Theme

The native Win32 interface uses custom-painted controls and original, reproducible skyline artwork. The library shows up to 15 icons per page. The Main Menu and Submenu remain available to select the palette when showing all types.

## Documentation

- [Getting started](docs/getting-started.md)
- [Generating icons](docs/generation.md)
- [Importing and tracing](docs/tracing.md)
- [Support and problem reports](docs/support.md)
- [Development and builds](docs/development.md)
- [Documentation roadmap](docs/roadmap.md)

The [documentation index](docs/index.md) is the starting point for future Metro City Centre SC4 documentation and GitHub Pages.

## Support

Use **Report a Problem** to review issue details, optional diagnostics and a screenshot. The wizard currently saves a local text report. No reporting backend is connected and no credentials are requested.

## License

See [LICENSE](LICENSE). Third-party artwork and template rights remain with their respective owners.
