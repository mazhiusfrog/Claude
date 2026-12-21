# Claude agent setup

Skills and configuration for Claude Code, shared across all projects.
Website work lives in a separate repo: github.com/mazhiusfrog/webdesign
Project status, open issues and where everything lives: `webdesign/docs/PROJECT.md`.

- `skills/` – installed skills (see `skills/SOURCES.md` for origin and licenses)
- `agents/` – custom agents (subagents)
- `install.sh` – links skills into `~/.claude/skills` and agents into `~/.claude/agents` (re-run after adding one)

| Skill / agent | Use for |
|---|---|
| **site-project** (coordinator skill) | Runs a client website job: brief → structure → design → content → build → review → delivery, tracked in `clients/<slug>/STATUS.md` |
| **site-reviewer** (agent, main model) | Independent read-only review of a built site; reports blockers/majors/minors and a verdict |
| **researcher** (agent, Sonnet) | Read-only web research with sources (tools, prices, laws, what others built) |
| **bug-hunter** (agent, Sonnet) | Read-only bug check of code; ranked findings with file:line and fix |
| **inbox-triage** (agent, Haiku) | Business Gmail: sorts client replies, writes drafts; never sends |
| frontend-design | Distinctive visual design for new sites |
| web-design-guidelines | Reviewing UI code against interface guidelines |
| web-quality-audit, performance, core-web-vitals, accessibility, seo, best-practices | Pre-delivery quality checks (Lighthouse areas) |
| seo-audit, schema, site-architecture | SEO, structured data, page structure and URLs |
| copywriting, cro | Page copy and conversion |
| cold-email | Outreach to prospective clients |

## Models
Main chat (Opus) orchestrates and edits. Sonnet agents do research and code checks; Haiku does cheap repeated jobs (inbox). Pro plan: run agents in bursts, not nonstop.

## Tools outside this repo
- Voice listener (hands-free speech to Claude Code): `C:\Users\User\voice-listener` (`run.bat`, README there). Start Claude Code with `claude-voice` (`~/.local/bin/claude-voice`, runs it in tmux session `claude`) so speech arrives without focusing the window.
- Connectors (claude.ai): Gmail (business account), Slack (`#agent-reports`, `#klientai`), Claude Docs. Sales setup: `webdesign/docs/SALES.md`.
