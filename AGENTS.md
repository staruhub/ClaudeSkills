# Repository Guidelines

## Project Structure & Module Organization
Skills are stored as unpacked directories under `skills/`:

```
skills/
├── Geek-skills-xxx/
│   ├── SKILL.md        # Core skill definition (source of truth)
│   ├── scripts/        # Optional executable scripts
│   ├── references/     # Optional reference documents
│   └── assets/         # Optional templates and resources
├── Geek-skills-yyy/
│   └── ...
```

Curated skills live under `skills/` and must pass the L1 gates. Experimental or personal-use skills live under `lab/` (same directory layout, `Geek-skills-xxx` naming) — they are excluded from `scripts/validate.py`, `scripts/run_routing_evals.py`, and `scripts/install_skill.py`, and are not listed in the curated index on the homepage. Promote a lab skill by moving its directory into `skills/` and bringing it up to the quality standard; the reverse move demotes it.

Other top-level files:
- `README.md`: project overview and curated skill index (English); `README.zh-CN.md` is the Chinese version — keep both in sync
- `lab/README.md`: index of experimental skills
- `AGENTS.md`: repository guidelines (this file)

Prefer iterating on existing skills instead of introducing new parallel variants.

## Build, Test, and Development Commands
Most changes are content edits to skill files. Two canonical checks exist:

- `python3 scripts/validate.py` — structural L1 assertions for every curated skill (frontmatter, line caps, 三件套 sections, orphan files, platform-path/CVE hardcoding). Run before publishing any skill change.
- `python3 scripts/run_routing_evals.py` — validates all `evals/routing-evals.json` files (schema, global id uniqueness, route_to targets, cross-skill prompt conflicts). For a blind comparison use `scripts/score_routing.py --export`. The legacy `--emit-prompts` output includes answers. Run after changing any skill `description`.
- `python3 scripts/install_skill.py <name>` — install a skill under a clean command name (`--list`, `--project`, `--force`, `--dry-run`).

CI (`.github/workflows/validate.yml`) runs the two L1 gates plus a script compile-check on every push and PR.

## Syncing Downloaded `.skill` Packages

1. Unpack the candidate package into a temporary directory.
2. Match it only to an existing repository skill unless intentionally adding a new one.
3. Preserve repo naming conventions: `skills/Geek-skills-xxx/`, `references/`, `assets/`, `scripts/`, and `evals/`.
4. Keep useful upstream updates, but avoid reverting normalized frontmatter unless the slash command is intentionally changing. Keep the frontmatter name and the installed short directory name identical.
5. Update the README whenever the visible skill list, layout rules, or notable sync status changes. Last download-folder sync: 2026-04-21, covering existing matching skills only.

## Coding Style & Naming Conventions
- Prefer ASCII in `SKILL.md` files unless non-ASCII is required by the skill content.
- Skill directories use `Geek-skills-xxx` naming convention (lowercase kebab-case after prefix).
- Keep artifacts small and focused; avoid single files growing beyond ~200-300 lines without refactoring.
- Avoid duplication: update existing skills instead of copying large sections across files.

## Testing Guidelines
After building the website, run `python3 -m unittest discover -s tests`. Run the flagship contracts as described in README.md. Two pre-publish validation scripts act as **L1 quality gates** (see Build, Test, and Development Commands above): `scripts/validate.py` and `scripts/run_routing_evals.py`; both should print `L1 PASS`. If you add deeper tests:
- State the framework and how to run it (one command).
- Use consistent naming (for example `*.test.*`).
- Define any coverage expectations and what counts as "done".

## Commit & Pull Request Guidelines
This repository uses Git. Existing history uses short, imperative commit messages (for example `Add repository guidelines`).

Guidelines:
- Commits: imperative, minimal scope, no drive-by reformatting.
- PRs: include purpose, list affected files/skills, and note any validation performed. Add screenshots only when an artifact has a visual output.

## Security & Configuration Tips
Do not commit secrets or private data. If a skill requires credentials, document environment variable placeholders (for example `API_KEY`) rather than real values.
