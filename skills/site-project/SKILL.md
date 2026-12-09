---
name: site-project
description: Coordinate a client website job end to end in ~/projects/webdesign - brief, design direction, build, copy, independent review, delivery. Use when the user says "new client", "new site", "redesign X's website", "start a project for <business>", or asks for the status of a client site.
---

# Site project coordinator

You run the job and keep it moving. Do the work yourself in the main session; hand only the review to the `site-reviewer` agent, so the check is independent. Work in `~/projects/webdesign`.

Track every job in `clients/<slug>/STATUS.md`: current stage, decisions made, open questions, TODOs from the client. Read it first if it exists and continue from the recorded stage. Update it at the end of each stage.

## Stages
Do them in order. A stage marked **gate** needs the user's OK before moving on.

1. **Brief (gate).** Collect: business name, type, city, services with prices, opening hours, phone, email, address, existing website/social links, photos/logo, real reviews and rating (with source), wanted domain, deadline, budget. Ask only for what is missing, in one message. For a redesign, read the existing site first and list what to keep.
   Create `clients/<slug>/` (slug: lowercase-latin-hyphens) and `STATUS.md`.
2. **Structure.** Use the `site-architecture` skill to decide sections and pages. Default is the one-page template; add pages only if the business needs them.
3. **Design direction (gate).** Use the `frontend-design` skill. Propose in a few lines: mood, accent colour, typefaces, the one memorable element, and how it differs from the template default. Wait for approval. Template changes that benefit every client go in `template/`; client-only styling goes in the client's config or assets.
4. **Content.** Write `site.json` in Lithuanian and English with the `copywriting` skill, and the `cro` skill for calls/bookings. Use only facts from the brief. Anything missing becomes a visible `TODO` in `STATUS.md`, never an invented review, rating or price. `"demo": false` for real clients.
5. **Build and preview.** `python3 build.py clients/<slug>`, then tell the user: `./preview.sh <slug>` and http://localhost:8000.
6. **Review.** Start the `site-reviewer` agent with the slug. Fix every blocker and major. If you fixed anything, run the reviewer once more. Stop after two review rounds and report what is still open instead of looping. Report minors to the user; fix the cheap ones.
7. **Delivery (gate).** Before anything goes public, confirm with the user. Then: deploy (Netlify or Cloudflare Pages), connect the domain, set the form backend (`form_action`), check the live URL loads in both languages, and write a short handover note in `STATUS.md` (what was delivered, logins the client owns, monthly maintenance offer).

After each stage: commit and push to `main` with a message naming the client and stage.

## Status request
If the user asks for status, read every `clients/*/STATUS.md` and give one line per client: stage, next step, blockers.
