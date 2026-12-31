@echo off
rem Opens the sample of the new look: the neon street (Godot). Double click.
setlocal
set "GODOT=%USERPROFILE%\Downloads\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64.exe"
if not exist "%GODOT%" (
  echo Godot 4.8 was not found here:
  echo %GODOT%
  pause
  exit /b 1
)
if not exist "%~dp0godot\.godot\imported" (
  echo First start: preparing the pictures and models, about half a minute...
  start "" /wait "%GODOT%" --headless --path "%~dp0godot" --import
)
start "" "%GODOT%" --path "%~dp0godot" res://neon/street.tscn
