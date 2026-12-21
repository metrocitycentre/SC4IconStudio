# RC distribution security investigation

## Original evidence

The Windows audit in [run 50740609007](https://github.com/metrocitycentre/SC4IconStudio/actions/runs/50740609007) downloaded the exact blocked and preceding GitHub Actions artifacts. Both inner ZIPs extracted successfully. Complete per-entry paths and sizes, executable metadata and PE import inspection are in `original-inventory.json`.

| Item | SHA-256 |
|---|---|
| Blocked inner ZIP | F17D338782079FFD009926DE108AE214DCA8C13C1EC69BAA68B2054CD2452258 |
| Blocked executable | 4C735F1628269AA4C3978346DFA654782CEF77366CABBCA2322493FE207EED43 |
| Previous inner ZIP | 8848C2A266A8929E97C4E0533AB0DCC61EEE067E7BA70EFC7F4FA1A2700B3542 |
| Previous executable | B9A608AC1C447766C64A5134F945700B3BB82E358BDB5713985E3344371F76E7 |

Both executables were unsigned. Both archives contained one executable and 41 DLLs. The blocked build added a CPython _uuid.pyd relative to the previous build. Both used Nuitka standalone with MSVC, without UPX or a one-file launcher. PE sections and imports showed no obvious packer. The drawing SVG dependency svgelements 1.9.6 is a Python package from PyPI, with MIT licensing. The source review found no obvious shell execution or embedded credentials.

Microsoft Defender on the isolated Windows runner scanned the original ZIP and extracted files with sample submission disabled. Both returned exit code 0, with no threats reported, using engine 1.1.26110.10 and signatures 1.467.102.0. This result is limited to that scanner and signature set.

## Diagnosis and changes

An unsigned executable with limited download reputation is a plausible contributor to a browser warning. The browser detection name and download-protection verdict were not supplied, so the cause is unconfirmed. The drawing editor is not established as the cause. Defender results cannot establish what Chrome will decide.

The release now uses an explicit runtime asset list, a fresh standalone build directory and separate source and binary archives. The build rejects extra executables, scripts and obvious UPX sections, checks x64 PE headers and ZIP integrity, and records file hashes. Unused duplicate source artwork and sprite data are omitted from the binary distribution. No application features or runtime dependencies were removed to address the warning.

## Follow-up

The executable is unsigned unless the publisher separately signs it with an Authenticode certificate. A reputable signing identity and timestamp can help establish publisher reputation. Obtain a trusted certificate and sign before computing final hashes. Never distribute the private key.

If a detection persists, record the exact browser warning, URL, timestamp, file hash and scanner detection name. With the owner's authorization, submit the specific file and evidence for review at [Microsoft Security Intelligence](https://www.microsoft.com/en-us/wdsi/filesubmission). For a Chrome Safe Browsing URL warning, use the [Google report form](https://safebrowsing.google.com/safebrowsing/report_error/). No third-party sample submission was performed during this investigation. Test the actual downloaded release with the affected browser before concluding the warning is resolved.
