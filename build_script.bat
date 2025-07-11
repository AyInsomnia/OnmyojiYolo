@echo off
nuitka ^
    --mingw64 ^
    --standalone ^
    --windows-console-mode=disable ^
    --enable-plugin=pyside6 ^
    --output-dir=output ^
    --remove-output ^
    --windows-icon-from-ico=.\icon.ico ^
    --include-data-file=icon.ico=.\icon.ico ^
    --windows-uac-admin ^
    --include-package-data=picture ^
    --include-package-data=modules ^
    --product-name=OnmyojiScript ^
    --file-version=1.0.0.2 ^
    OnmyojiScript.py
