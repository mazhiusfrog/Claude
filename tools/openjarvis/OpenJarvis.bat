@echo off
title OpenJarvis
cd /d "%USERPROFILE%"
set "PATH=%PATH%;%USERPROFILE%\.local\bin;%LOCALAPPDATA%\OpenJarvis\bin"
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
echo Starting OpenJarvis. Your browser opens in a moment. Close this window to stop it.
call jarvis gui
pause
