# harness-pyright-lsp

Vendored from anthropics/claude-plugins-official@c9308d8f85c0dd11919e9c9620743e5246980241, entry `pyright-lsp`, by `/setup-harness`.

Vendored rather than enabled from the marketplace because a marketplace source cannot be pinned to a commit, so every machine would get whatever `main` is. The launch pins Microsoft's npm pyright at the repo's one version (ADR 0038 names every site to bump together); `.claude/settings.json` disables the upstream plugin so only this server registers.
