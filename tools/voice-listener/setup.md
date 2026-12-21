# Setup on a new PC (Windows + WSL)
1. Windows: `python -m venv C:\Users\User\voice-listener\.venv`
2. `C:\Users\User\voice-listener\.venv\Scripts\python -m pip install faster-whisper sounddevice numpy nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`
3. Copy `run.bat` from here to `C:\Users\User\voice-listener\`.
4. WSL: `~/.local/bin/claude-voice` (copy below) starts Claude Code in tmux session `claude`.

```bash
#!/usr/bin/env bash
if tmux has-session -t claude 2>/dev/null; then exec tmux attach -t claude; fi
exec tmux new-session -s claude -c "$PWD" claude "$@"
```
Test without a mic: make a 16 kHz mono WAV and run `listener.py --test-file file.wav`.
