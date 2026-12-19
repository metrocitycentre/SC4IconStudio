# Windows icon handoff

The Phase B prototype uses the MCC icon through Qt and sets a Windows AppUserModelID. The multi-resolution icon is `assets/theme/mcc-studio.ico`.

For the future Phase E Nuitka standalone build, include `--windows-icon-from-ico=assets/theme/mcc-studio.ico` and bundle the `assets` directory. Test the executable's Explorer, taskbar and title-bar icons on Windows 11. No compiled executable is produced in Phase B.
