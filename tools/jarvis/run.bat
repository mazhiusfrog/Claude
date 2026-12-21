@echo off
rem Copy this file to C:\Users\User\jarvis\ . The code lives in the Claude repo in WSL (one copy,
rem backed up on GitHub); the task database jarvis.db is kept next to this file, outside the repo.
title Jarvis
py -3 "\\wsl.localhost\claude-box\home\klaudijus\projects\Claude\tools\jarvis\jarvis.py" --data "%~dp0." %*
pause
