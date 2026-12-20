$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$python = Join-Path (Get-Location) '.venv315/Scripts/python.exe'
if (!(Test-Path $python)) { throw 'Create .venv315 with Python 3.15 first. See README.md.' }
$env:PYTHONPATH = 'src'
& $python -m nuitka --standalone --lto=no --enable-plugin=pyside6 --assume-yes-for-downloads --windows-console-mode=disable --windows-icon-from-ico=assets/theme/mcc-studio.ico --windows-company-name='The Regional Municipality of Metropolitan City Centre' --windows-product-name='SC4 Icon Studio' --windows-file-version=0.4.0.0 --windows-product-version=0.4.0.0 '--output-filename=SC4 Icon Studio.exe' --include-data-dir=assets/icons=assets/icons --include-data-dir=assets/theme=assets/theme --include-data-dir=assets/easter-egg=assets/easter-egg --output-dir=build run.py
if ($LASTEXITCODE -ne 0) { throw 'Nuitka build failed.' }
