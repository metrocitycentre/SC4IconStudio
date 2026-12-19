# Python 3.15 validation

Tested on Linux x86-64 with CPython 3.15.3, PySide6-Essentials 6.12.1, Shiboken6 6.12.1 and Pillow 13.0.0.

- All eight unittest cases passed, including reference pixel comparisons, palette selection, search, pagination and dialog previews.
- All seven Qt interface captures succeeded. Their pixels matched the previous Linux captures.
- The same tests passed with QT_SCALE_FACTOR=1.5.
- QtSvg imported successfully with Essentials.

The Qt dependency was reduced from the full PySide6 distribution to Essentials. Future features requiring add-on Qt modules must update requirements and rerun tests.

Windows 11, native title bars and Windows high-DPI behavior still require testing on Windows. This is a Phase B prototype, and unimplemented Phase C–E features remain untested.
