# Jarvis (local assistant)

Personal assistant that runs fully on this PC: no internet, no tokens. Built 2026-12-21.

## Use
Double-click `C:\Users\User\jarvis\run.bat`, leave the window open; the dashboard opens at http://127.0.0.1:8765/.
Type a task, Enter. Click a task to see the votes, the answer and the checker's note.

## How it works
- **Ollama** (Windows app, installed with winget, starts with Windows) runs the model on the GPU (RTX 3050 8 GB).
- **Model:** `qwen3:8b` (5.2 GB, 100% GPU). Thinking mode off (`think: false`) for speed.
- **Voting:** every agent in `agents.json` sees the task and the other agents' jobs, and scores 0-10 how much better it fits.
  Highest wins (tie: first listed). The winner answers, then a checker marks it ok / not ok.
- **Dashboard** (`dashboard.html`): tasks per day (26 weeks), weekday x hour heat map, tasks per agent, task list. Polls every 2 s.
- **Storage:** `C:\Users\User\jarvis\jarvis.db` (SQLite, private, not in the repo). Unfinished tasks resume on restart.
- `jarvis.py` is standard-library Python only (Windows Python 3.14 via `py -3`), no venv. Serves 127.0.0.1 only; rejects other Host headers and non-JSON posts.

## Change it
- Agents, prompts, model, port, checker on/off: `agents.json`, then restart run.bat.
- Other model: `ollama pull <name>` in Windows, set `model` in `agents.json`. 8 GB VRAM: stay at ~8B parameters or below.

## Speed (measured 2026-12-21)
5 votes + answer + check: ~20 s warm, ~2.5 min on first task after start (model load). Model stays loaded 30 min.

## Open / next
- Voice: connect `tools/voice-listener` (wake word "Jarvis") and speak answers with a local text-to-speech.
- Hands: safe actions (open apps, read files, drafts); anything risky asks first.
- Memory of the user's clients and preferences between tasks.
