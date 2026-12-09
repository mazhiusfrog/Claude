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
| **site-reviewer** (agent) | Independent read-only review of a built site; reports blockers/majors/minors and a verdict |
| frontend-design | Distinctive visual design for new sites |
| web-design-guidelines | Reviewing UI code against interface guidelines |
| web-quality-audit, performance, core-web-vitals, accessibility, seo, best-practices | Pre-delivery quality checks (Lighthouse areas) |
| seo-audit, schema, site-architecture | SEO, structured data, page structure and URLs |
| copywriting, cro | Page copy and conversion |
| cold-email | Outreach to prospective clients |
