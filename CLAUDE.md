# Claude agent repo

Holds skills and Claude Code configuration shared across projects. Client website work belongs in `~/projects/webdesign`, not here.

## Working style
- Read files before editing. Don't re-read unless changed.
- Concise in output. No filler, emojis or em-dashes in chat.
- Don't guess APIs, versions, flags or package names. Check docs or code first.

## Skills
- Skills live in `skills/<name>/`, agents in `agents/<name>.md`; `./install.sh` links them into `~/.claude/`.
- Before adding a skill from the internet: clone into a scratch folder, read every file, check for scripts, network calls and hidden text, record source, commit and license in `skills/SOURCES.md`.

## Folders and GitHub
- One folder per project: `~/projects/<name>`, or `Claude/tools/<name>` for a small tool. Map in README.md.
- Commit and push when a task step is done. Public repo: never secrets or client data.

## Docs are for the next agent
- Record what can't be read from code: decisions, accounts, rules, status, open items. Short, factual, dated.
- Update the doc you changed things for in the same commit (`webdesign/docs/PROJECT.md`, `SALES.md`, client `STATUS.md`, this repo's README).

## Agents
- Delegate with the agents in `agents/`; pick the cheapest model that can do the job. Agents report, the main chat edits.
- Post agent results to Slack `#agent-reports` when the user asks for agent work.
- Never send email, Slack DMs to others or anything client-facing without the user's approval.
