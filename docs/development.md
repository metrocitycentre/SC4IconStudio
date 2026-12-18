# Development

The application is a freestanding Win32 C program. The build currently uses Linux x86-64 GCC, GNU binutils with PE targets, Python 3 and Pillow.

From the repository root, install Pillow and run

```sh
python3 -m pip install Pillow
sh work/build.sh
gcc -O2 tests/test-trace.c -o /tmp/sc4-trace-test
gcc -O2 tests/test-intent.c -o /tmp/test-intent
/tmp/test-intent
/tmp/sc4-trace-test
gcc -O2 tests/test-intent.c -o /tmp/test-intent
/tmp/test-intent
```

The executable is written to `app/SC4 Icon Studio.exe`. The build extracts named layers from assets/Panda-Menu-Icon-Template.psd, reads assets/mainmenu_list-csv.csv, and regenerates icon sprites, embedded photos and Windows resources. Build scripts run from the repository root.

## Source map

- `app/src/main.c` contains the window, menus and rendering.
- `app/src/trace.c` contains local contour tracing.
- `app/src/support.c` contains the report review workflow.
- `app/src/ollama-service.c` and `stream.c` handle local generation.
- `work/` contains resource generators and build scripts.
- `assets/` contains embedded photo and wordmark resources.

Test the executable on Windows 11 with and without Ollama before release. The build is unsigned. Public signing and release publishing remain separate steps.
