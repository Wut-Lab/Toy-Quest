@echo off
rem Starts the newest version of the game (game_versions\v2). The first time, Godot prepares the game's files.
set "GODOT=%~dp0tools\godot\Godot_v4.8-stable_win64"
set "GAME=%~dp0game_versions\v2\godot"
if not exist "%GAME%\.godot\imported" (
  echo Getting the game ready. This happens only once and can take a minute or two...
  "%GODOT%_console.exe" --headless --path "%GAME%" --import >nul 2>&1
)
start "" "%GODOT%.exe" --path "%GAME%"
