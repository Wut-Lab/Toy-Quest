@echo off
rem Imports the model on first launch (and whenever it changes), then starts the game.
set GODOT=%~dp0tools\godot\Godot_v4.8-stable_win64_console.exe
set GAME=%~dp0tools\godot\Godot_v4.8-stable_win64.exe
echo Preparing the nutcracker model (first launch can take ~20 seconds)...
"%GODOT%" --headless --path "%~dp0game_versions\v1\godot" --import >nul 2>&1
start "" "%GAME%" --path "%~dp0game_versions\v1\godot"
