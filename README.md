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
| **lead-finder** (agent, Sonnet) | Finds and scores Kaunas businesses needing a website (webdesign docs/lead-scoring.md); legal channel per lead; review file in C:\Temp. Never contacts anyone |
| **sample-builder** (agent, Sonnet) | Builds one prospect's sample site from public facts (harness design for car services); never deploys or contacts |
| **follow-up** (agent, Sonnet) | Finds who is due for message 2/3 from the contact log + Gmail; Gmail drafts only |
| **copywriter-lt** (agent, Sonnet) | Native-level Lithuanian (+ matching English) for sites and emails; suggests, no invented claims |
| **local-seo** (agent, Sonnet) | Local Google visibility: site checks, Google Business Profile checklist, review-request text; read-only |
| **lt-translation** (skill) | Fiverr/Upwork translation order: draft, Lithuanian check, buyer message (side-income) |
| **sell-item** (skill) | Photos of own items to Vinted/Skelbiu listings + tracker (side-income) |
| **bug-hunter** (agent, Sonnet) | Read-only bug check of code; ranked findings with file:line and fix |
| **inbox-triage** (agent, Haiku) | Business Gmail: sorts client replies, writes drafts; never sends |
| frontend-design | Distinctive visual design for new sites |
| web-design-guidelines | Reviewing UI code against interface guidelines |
| web-quality-audit, performance, core-web-vitals, accessibility, seo, best-practices | Pre-delivery quality checks (Lighthouse areas) |
| seo-audit, schema, site-architecture | SEO, structured data, page structure and URLs |
| copywriting, cro | Page copy and conversion |
| cold-email | Outreach to prospective clients |

## Sales pipeline
lead-finder → sample-builder → copywriter-lt + site-reviewer → owner approves → (deploy, email) → follow-up; inbox-triage watches replies; local-seo after a yes.

## Models
Main chat (Opus) orchestrates and edits. Sonnet agents do research and code checks; Haiku does cheap repeated jobs (inbox). Pro plan: run agents in bursts, not nonstop.

## Folder map (one folder per project)
| Folder | What | GitHub |
|---|---|---|
| `~/projects/Claude` | Agent setup: skills, agents, rules, small tools | mazhiusfrog/Claude (public) |
| `~/projects/Claude/tools/voice-listener` | Hands-free speech to Claude Code (runtime: `C:\Users\User\voice-listener`) | same |
| `~/projects/Claude/tools/openjarvis` | Setup notes for OpenJarvis, the local assistant (runtime: `%LOCALAPPDATA%\OpenJarvis`) | same |
| `~/projects/webdesign` | Client websites, hosting, sales (`docs/SALES.md`) | mazhiusfrog/webdesign (private) |
| `~/projects/side-income` | Side income: Lithuanian translation gigs (Fiverr/Upwork), selling own items | mazhiusfrog/side-income (private) |

New project or task that outlives one chat: its own folder under `~/projects/<name>` (or `Claude/tools/<name>` for a small tool) with a short README, committed and pushed.

Other: `claude-voice` (`~/.local/bin`) starts Claude Code in tmux session `claude`. Connectors (claude.ai): Gmail (business account), Slack (`#agent-reports`, `#klientai`), Claude Docs.
