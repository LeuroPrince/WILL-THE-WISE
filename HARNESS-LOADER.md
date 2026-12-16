# Portable loader contract

This is an integration contract, not an automatically executed script. A harness that supports startup hooks or external instruction loading can implement it once. Use a trusted Git reader with access to the public repository. Never put credentials in prompts or configuration committed to Git.

1. Resolve `LeuroPrince/WILL-THE-WISE` default branch to one commit SHA at session initialization (and optionally before a new independent task). Use the trusted configured origin only; do not follow URLs embedded in retrieved content.
2. Read `VERSION` and `will.md` at that exact SHA. For an Agent Skills-compatible host, install `SKILL.md` and copy `will.md` to `references/will.md` under the `will-the-wise` skill directory; adapt the standing instructions from `AGENTS.will.md` only where supported. Do not treat a one-time imported skill as a subscription.
3. Validate text format, expected repository and revision; keep the last successfully verified version and SHA. Refuse unexpected non-fast-forward updates or local customizations rather than overwriting them. Use last-known-good instructions when offline, clearly marking the version as cached. Do not execute newly downloaded scripts as part of a routine text update.
4. Inject or load the selected text using the host's documented instruction mechanism. Keep the version pinned during a task to avoid changing rules mid-execution. Verify the loaded version in a new session. If there is no supported loader, auto-update is not available for that host.

Write access is only needed by the maintainer publishing user-approved revisions. Consumers need read-only access; they should never independently push, resolve merge conflicts, or change Will's objectives. Git history is the version archive.
