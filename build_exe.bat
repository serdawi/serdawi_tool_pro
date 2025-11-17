@echo off
REM Build EXE with PyInstaller
pip install -r requirements.txt
pyinstaller --onefile --noconsole --name AhmedVideoTool --add-binary "bin/ffmpeg.exe;bin" main.py
echo Done. Check the "dist" folder.
pause
