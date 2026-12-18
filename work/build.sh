set -eu
mkdir -p work/libs
python3 work/assets.py
python3 work/icons.py
python3 work/catalog.py
python3 work/prepare.py
python3 work/metropolitan-art.py
objcopy -I binary -O pe-x86-64 -B i386:x86-64 --rename-section .data=.rdata,alloc,load,readonly,data,contents work/metropolitan.bin work/metropolitan.obj
for item in 'user32 RegisterClassW CreateWindowExW DefWindowProcW ShowWindow UpdateWindow GetMessageW TranslateMessage DispatchMessageW SendMessageW PostQuitMessage LoadCursorW LoadIconW SetWindowTextW GetWindowTextW InvalidateRect AdjustWindowRectEx MessageBoxW GetSystemMetrics EnableWindow PostMessageW BeginPaint EndPaint IsDialogMessageW DestroyWindow CreateMenu CreatePopupMenu GetSysColorBrush LoadImageW AppendMenuW SetMenu DestroyMenu SetFocus SetTimer KillTimer SetWindowPos FillRect DrawTextW GetClientRect GetWindowDC ReleaseDC PrintWindow GetWindowRect TrackPopupMenu SetForegroundWindow GetDC GetDlgItem IsChild SetProcessDpiAwarenessContext GetDpiForSystem DrawIconEx DrawFocusRect OpenClipboard EmptyClipboard CloseClipboard SetClipboardData' 'dwmapi DwmSetWindowAttribute' 'comctl32 InitCommonControlsEx SetWindowSubclass DefSubclassProc RemoveWindowSubclass' 'kernel32 SearchPathW GetEnvironmentVariableW Sleep CreateJobObjectW SetInformationJobObject AssignProcessToJobObject CreateProcessW ResumeThread TerminateProcess CreateThread WideCharToMultiByte GetCommandLineW GetModuleHandleW GetModuleFileNameW GetFileAttributesW CreateDirectoryW CreateFileW WriteFile ReadFile CloseHandle GetPrivateProfileStringW WritePrivateProfileStringW ExitProcess GetLocalTime GetSystemTimeAsFileTime FileTimeToSystemTime GetFileSize GetPrivateProfileIntW SetFilePointer GetLastError CreateEventW SetEvent ResetEvent WaitForSingleObject GetTickCount64 GetProcAddress GlobalAlloc GlobalLock GlobalUnlock GlobalFree' 'gdi32 SetMapMode SetWindowExtEx SetViewportExtEx CreatePen RoundRect SetBkMode GetStockObject StretchDIBits CreateFontW DeleteObject SetBkColor CreateSolidBrush SelectObject SetTextColor CreateCompatibleDC CreateCompatibleBitmap DeleteDC BitBlt' 'shell32 SHGetFolderPathW SHGetPathFromIDListW SHBrowseForFolderW ShellExecuteW' 'ole32 CoTaskMemFree CoInitializeEx CoUninitialize' 'comdlg32 GetOpenFileNameW GetSaveFileNameW' 'gdiplus GdiplusStartup GdiplusShutdown GdipCreateBitmapFromFile GdipGetImageRawFormat GdipGetImageWidth GdipGetImageHeight GdipCreateBitmapFromScan0 GdipGetImageGraphicsContext GdipDrawImageRectI GdipSetInterpolationMode GdipDeleteGraphics GdipDisposeImage GdipCreateBitmapFromHBITMAP GdipSaveImageToFile GdipCreateFromHDC' 'winhttp WinHttpOpen WinHttpConnect WinHttpOpenRequest WinHttpSetTimeouts WinHttpSendRequest WinHttpReceiveResponse WinHttpReadData WinHttpCloseHandle WinHttpQueryHeaders WinHttpSetOption WinHttpSetStatusCallback'; do
 set -- $item; dll=$1; shift
 { echo "LIBRARY $dll.dll"; echo EXPORTS; for sym in "$@"; do echo "$sym"; done; } > "work/libs/$dll.def"
 ld -mi386pep --dll --out-implib "work/libs/$dll.a" -o "work/libs/$dll.stub" "work/libs/$dll.def" 2>/dev/null || true
done
gcc -c -Os -ffreestanding -fno-builtin -fno-stack-protector -fno-asynchronous-unwind-tables -fno-unwind-tables -fshort-wchar -fpie -mabi=ms -mno-red-zone -fstack-clash-protection -o work/main.o app/src/main.c
python3 work/convert.py work/main.o work/main.obj
ld -mi386pep --entry entry --subsystem windows --dynamicbase --nxcompat --no-insert-timestamp -o 'app/SC4 Icon Studio.exe' work/main.obj work/resources.obj work/eggphotos.obj work/metropolitan.obj work/libs/*.a

python3 work/patch-resource.py "app/SC4 Icon Studio.exe"
