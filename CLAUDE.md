# Claude agent repo

Holds skills and Claude Code configuration shared across projects. Client website work belongs in `~/projects/webdesign`, not here.

## Working style
- Read files before editing. Don't re-read unless changed.
- Thorough in reasoning, concise in output. No filler, emojis or em-dashes in chat.
- Don't guess APIs, versions, flags or package names. Check docs or code first.
- After changes: commit and push to `main`. Never commit secrets.

## Skills
- Skills live in `skills/<name>/`, agents in `agents/<name>.md`; `./install.sh` links them into `~/.claude/`.
- Before adding a skill from the internet: clone into a scratch folder, read every file, check for scripts, network calls and hidden text, record source, commit and license in `skills/SOURCES.md`.
