@echo off
rem Opens IndieVerse with the new Blender look. Extra words are passed on to the game.
set COZY_ART=1
cd /d "%~dp0game\build\win_amd64"
start "" IndieVerse.exe %*
