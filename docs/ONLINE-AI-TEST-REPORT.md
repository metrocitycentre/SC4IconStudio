# Online services and visual refinement

## Implemented

- Connected navigation styling, blended right-aligned header art, updated description, Exit, submenu-wide filtering and right-aligned check indicator.
- Iconify search with debouncing, bounded SQLite caching, license filtering, safe SVG subset rendering and export attribution.
- Replaced the runtime Ollama integration with Pollinations and optional custom image endpoints. Windows credentials are stored using Credential Manager.
- Rotating logs, independent service checks and cancellable background requests.

## Validation

- Local automated suite passed on Linux with Python 3.12 and Qt offscreen. Includes rendering, import tracing, UI, reporting, cache, SVG validation and a loopback custom API.
- Qt smoke tests passed with simulated 125% and 150% scale factors. These do not replace native Windows DPI testing.
- Live Iconify search, SVG download and rendering were tested. Unsupported SVGs were rejected.
- A live anonymous Pollinations Classic image was returned and converted to a silhouette in the development environment. The service may rate-limit shared IPs or change availability.
- Authenticated Pollinations and Windows Credential Manager require real credentials and Windows respectively. They were not live-tested locally.
- Windows packaging and executable smoke testing are performed by the Windows portable workflow. Native Windows display scaling and interactive desktop testing remain for the release tester.
