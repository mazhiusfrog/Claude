# Voice listener for Claude Code

Hands-free voice input. Runs on Windows, listens all the time, and types what you say into
the Claude Code window. Speech is turned into text on your own PC (GPU), nothing is uploaded.

## Use
Double-click `C:\Users\User\voice-listener\run.bat` and leave its window open. Everything you say is sent to Claude Code.
No wake word: anything the mic hears while it runs becomes a message (Discord, TV, people nearby).

- **"Pause listening"** / **"Resume listening"** mute and unmute it.
- Close the window to stop it completely.
- Want a wake word back? Run `.venv\Scripts\python listener.py` (wake word "Claude").

Sounds: high beep = sent, mid beep = wake word heard, low beep = not sent (see the window for why).

## Background mode (no need to look at the window)
Start Claude Code in Ubuntu with `claude-voice` instead of `claude` (`claude-voice --continue`
resumes the last conversation). It runs Claude Code inside tmux session "claude", and the
listener sends your speech straight into it, even while you're in a game or browser.
The listener window says at startup which mode it found. Running `claude-voice` again
reattaches to the same session.

## Safety checks (typing mode, used when claude-voice isn't running)
Text is only typed when the focused window is Windows Terminal and its title looks like
Claude Code (starts with a symbol like ✳). Not typed into browsers, Discord, games or plain
shell tabs, and not while Ctrl/Alt/Shift/Win is held.

Known limit: if Claude Code is showing a permission question when you speak, the typed text
and Enter go to that question. Use `--no-enter` if that worries you.

## Options
`run.bat --help` lists them. Useful ones:
- `--model medium` more accurate, slower (`small` is default)
- `--language auto` for Lithuanian or mixed speech
- `--silence 5` seconds of quiet that end a message
- `--max-segment 120` longest message in seconds
- `--mic 12` choose a microphone (`--list-mics`)
- `--no-enter` type but don't send

Files: code here (`listener.py`); Windows runtime in `C:\Users\User\voice-listener` (`.venv`, `run.bat`, `test.wav`). New PC: `setup.md`.

Defaults in run.bat: no wake word, 5 s of silence ends a message, max 120 s per message. Background mode refuses to send while Claude Code shows a question (permission prompt).

Test without a mic: `C:\Users\User\voice-listener\.venv\Scripts\python listener.py --test-file C:\Users\User\voice-listener\test.wav`
