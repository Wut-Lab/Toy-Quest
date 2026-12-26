@echo off
rem Serves this folder to your own browser only. Close this window to stop.
start "" http://localhost:8766/
"C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -m http.server 8766 --bind 127.0.0.1 --directory "%~dp0."
