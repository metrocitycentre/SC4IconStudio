param(
    [string]$Python = 'python',
    [string]$OutputRoot = 'dist-release'
)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$out = [IO.Path]::GetFullPath($OutputRoot)
# A new directory avoids mixing stale build files into a release.
$build = Join-Path ([IO.Path]::GetTempPath()) ('sc4-nuitka-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $build, $out | Out-Null
$env:PYTHONPATH = 'src'
$argsList = @('-m','nuitka','--standalone','--lto=no','--msvc=latest',
    '--assume-yes-for-downloads','--enable-plugin=pyside6','--windows-console-mode=disable',
    '--windows-icon-from-ico=assets/theme/mcc-studio.ico',
    '--windows-company-name=The Regional Municipality of Metropolitan City Centre',
    '--windows-product-name=SC4 Icon Studio','--windows-file-version=0.4.0.0',
    '--windows-product-version=0.4.0.0','--output-filename=SC4 Icon Studio.exe',
    '--include-data-files=assets/icons/*.rgba=assets/icons/',
    '--include-data-files=assets/icons/catalog.json=assets/icons/catalog.json',
    '--include-data-files=assets/icons/sprites.dat=assets/icons/sprites.dat',
    '--include-data-files=assets/theme/*.svg=assets/theme/',
    '--include-data-dir=assets/easter-egg=assets/easter-egg',
    "--output-dir=$build","--report=$build/nuitka-report.xml",'run.py')
$themeArgs = foreach ($name in @('mcc-studio.ico','mcc-studio-master.png','mcc-chainlink.webp',
                                'banner-blended.png','sidebar.png','wordmark-white.webp')) {
    "--include-data-files=assets/theme/$name=assets/theme/$name"
}
$argsList = $argsList[0..($argsList.Count-2)] + $themeArgs + 'run.py'
& $Python @argsList
if ($LASTEXITCODE -ne 0) { throw 'Nuitka build failed' }
$dist = Join-Path $build 'run.dist'
# Qt's optional PDF image plugin requires Qt6Pdf, which this application
# does not use or bundle. Do not ship a plugin with a missing dependency.
$pdfPlugin = Join-Path $dist 'PySide6/qt-plugins/imageformats/qpdf.dll'
if (Test-Path -LiteralPath $pdfPlugin) {
    Remove-Item -LiteralPath $pdfPlugin
}
& $Python packaging/package_release.py --standalone $dist --output $out
if ($LASTEXITCODE -ne 0) { throw 'Release validation failed' }
Write-Output "Release output: $out"
Write-Output "Build report and intermediate files: $build"
