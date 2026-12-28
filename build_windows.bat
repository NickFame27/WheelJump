\
    @echo off
    setlocal
    cd /d "%~dp0"

    echo [1/4] Checking Python...
    py -3 --version >nul 2>&1
    if errorlevel 1 (
        echo Python 3 was not found. Install Python 3 from https://www.python.org/
        echo Then run this file again.
        pause
        exit /b 1
    )

    echo [2/4] Installing build dependencies...
    py -3 -m pip install --upgrade pip
    if errorlevel 1 goto :failed
    py -3 -m pip install -r requirements-build.txt
    if errorlevel 1 goto :failed

    echo [3/4] Building WheelJump.exe...
    py -3 -m PyInstaller --noconfirm --clean --onefile --windowed ^
      --name WheelJump --collect-all pynput WheelJump.py
    if errorlevel 1 goto :failed

    echo [4/4] Checking the Windows executable...
    py -3 -c "from pathlib import Path; p=Path('dist/WheelJump.exe'); d=p.read_bytes(); assert d[:2]==b'MZ', 'Not a Windows PE executable'; o=int.from_bytes(d[0x3c:0x40], 'little'); assert d[o:o+4]==b'PE\0\0', 'Invalid PE signature'; print('PE check passed:', p.resolve(), 'size:', len(d), 'bytes')"
    if errorlevel 1 goto :failed

    echo.
    echo SUCCESS: dist\WheelJump.exe
    pause
    exit /b 0

    :failed
    echo.
    echo BUILD FAILED. Read the error above.
    pause
    exit /b 1
