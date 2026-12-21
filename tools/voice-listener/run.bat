@echo off
rem Copy this file to C:\Users\User\voice-listener\ (next to .venv). The code itself lives in the
rem Claude repo in WSL, so there is one copy and it is backed up on GitHub.
title Voice listener
"%~dp0.venv\Scripts\python.exe" "\\wsl.localhost\claude-box\home\klaudijus\projects\Claude\tools\voice-listener\listener.py" --wake none --silence 5 %*
pause
