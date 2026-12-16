# Will the Wise

A portable cognitive and collaborative architecture for scientific research, engineering, and human-AI development.

This public repository contains only generic, deliberately publishable instructions and tooling. It is the canonical source of Will; local configurations, private knowledge, credentials, research data, and conversation history are excluded.

## Usage

- Read `will.md` for the full architecture.
- `AGENTS.will.md` is a managed user-level Codex instruction block.
- `SKILL.md` is an Agent Skills entry point; install the canonical text at `references/will.md`.
- `CHATGPT-LOADER.md` and `HARNESS-LOADER.md` describe runtime integration.
- `VERSION` and `CHANGELOG.md` identify releases.

## Windows / Codex

Use a dedicated checkout, not a research workspace. Clone the public repository using Git. Review `tools/sync_will.py` before running it. Python 3.9+ is required.

```powershell
git clone https://github.com/LeuroPrince/WILL-THE-WISE.git
Set-Location WILL-THE-WISE
python tools/sync_will.py --repo . --update-checkout --dry-run
python tools/sync_will.py --repo . --update-checkout
```

The updater is pull-only, preserves unrelated instructions, refuses unexpected local changes, backs up changed configuration, and checks deployed files. Restart Codex to load the new global instructions. For unattended updates, copy the reviewed updater to a separate local directory, then use Windows Task Scheduler with absolute Python, script and checkout paths, at logon and a reasonable periodic interval. Never automatically execute freshly downloaded code. Use a single instance and inspect its exit status. The updater does not push local files.

## Maintenance

Only approved changes are published. Read AGENTS.md before editing. Keep Git history for prior versions. Never include local paths identifying an individual, private configurations, credentials, data, or logs in a public commit. Never commit the contents of a user's actual Codex home. A local clone and a running model are distinct from the published revision.
