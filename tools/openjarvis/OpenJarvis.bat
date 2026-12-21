@echo off
setlocal EnableDelayedExpansion
title OpenJarvis
cd /d "%USERPROFILE%"
set "PATH=%PATH%;%USERPROFILE%\.local\bin;%LOCALAPPDATA%\OpenJarvis\bin"
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
rem GPU speech recognition needs the CUDA libraries from pip (cublas, cudnn) on PATH
for /d %%D in ("%LOCALAPPDATA%\OpenJarvis\src\.venv\Lib\site-packages\nvidia\*") do if exist "%%D\bin" set "PATH=%%D\bin;!PATH!"
echo Starting OpenJarvis. Your browser opens in a moment. Close this window to stop it.
call jarvis gui
pause
