@echo off
rem QR receiver. Extra options: --workers 4  --downscale  --out D:\incoming
cd /d "%~dp0"
"%~dp0python\python.exe" "%~dp0qr_receiver.py" %*
if errorlevel 1 pause
