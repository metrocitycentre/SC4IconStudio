# Windows release build

Use Windows 11 x64, 64-bit Python 3.15 and the Visual Studio C++ build tools. Create a fresh virtual environment, install the pinned runtime and build requirements from official PyPI, and run the tests.

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --index-url https://pypi.org/simple --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --index-url https://pypi.org/simple -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\packaging\build-windows.ps1 -Python .\.venv\Scripts\python.exe -OutputRoot dist-release
```

Nuitka builds a one-file executable with MSVC. Its bootstrap extracts the bundled runtime and assets to a temporary directory at launch. UPX is not used. One-file extraction can increase startup time and may trigger additional antivirus scrutiny. A fresh temporary build directory prevents stale files entering the ZIP. The packaging script checks PE architecture, tests ZIP integrity and writes SHA-256 hashes. It also creates the independent source ZIP from an explicit allowlist. The XML build report stays outside the distribution.

The Windows workflow runs the compiled executable at three Qt scale factors, scans the release locally with Defender when available, and publishes the two ZIPs and hash manifest separately. A valid code-signing certificate is required for Authenticode signing. No certificate or private key is included.

The portable folder contains the compiled application, CPython runtime, Qt
libraries and plugins, and Python extension modules. Keep the entire extracted
folder together. The unused PDF image plugin is removed because its Qt PDF
dependency is not bundled. Packaging checks the Python runtime and required
Qt plugins explicitly. CI launches with a system-only PATH and without
Python or Qt environment overrides. This does not replace testing on clean
Windows 10 and Windows 11 desktops.

The EXE contains the application, CPython runtime, Qt libraries and plugins, Python extension modules and application assets. CI launches the packaged EXE with a system-only PATH and without Python or Qt environment overrides. This does not replace testing on clean Windows 10 and Windows 11 desktops.
