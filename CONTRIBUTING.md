# Contributing

Thanks for your interest in contributing. EVMORE is an experimental, unaudited contract system from Cryptuon Research. Contracts and APIs may change. Issues and PRs are welcome.

## Pick an issue

- Browse the [roadmap board](https://github.com/orgs/cryptuon/projects/1) or the issue labels:
  [`good first issue`](https://github.com/cryptuon/evmore/labels/good%20first%20issue) (small and well defined),
  [`help wanted`](https://github.com/cryptuon/evmore/labels/help%20wanted) (maintainers would welcome a PR), and
  [`agent-ready`](https://github.com/cryptuon/evmore/labels/agent-ready) (scoped with file pointers and acceptance criteria).
- Comment on the issue to claim it before you start. If you go quiet for two weeks, the issue is open to others again.
- Open one PR per issue and link it with `Fixes #N`.
- Design questions (reward rule, owner powers, difficulty) are discussed in [Discussions](https://github.com/cryptuon/evmore/discussions) before code is written.
- The org-wide guide is at https://github.com/cryptuon/.github/blob/main/CONTRIBUTING.md. [AGENTS.md](AGENTS.md) has the exact commands CI runs and the repo layout.

## Development setup

```sh
npm ci                        # Hardhat
uv sync --locked              # Python 3.12+ environment
uv run --locked ape compile
uv run --locked ape test
```

Only use the local Hardhat node or a public testnet. Never use a funded mainnet key in tests, scripts or examples, and never commit keys or RPC URLs.

## Reporting issues

When opening an issue, please include:

- The version (or commit) you're on
- Your platform / language runtime version
- A minimal reproduction
- What you expected vs. what happened

If you have a fix or workaround, mention it — even partial information helps.

## Pull requests

1. **Fork** the repository and create a feature branch from `main`.
2. **Make focused changes**: keep each PR scoped to one logical change.
3. **Add tests** for new behavior or bug fixes when there's a reasonable place to put them.
4. **Run existing tests** locally and ensure they pass.
5. **Write a clear commit message** that explains *why* the change is needed, not just *what* changed.
6. **Open a PR** with a description that covers motivation, approach, and any tradeoffs.

Smaller, well-described PRs are merged faster than large multi-purpose ones.

## Code style

- Match the existing style in the file you're editing.
- If the repo has a formatter or linter configured (`rustfmt`, `black`, `prettier`, etc.), run it before pushing.
- Add type annotations where the language supports them.
- Avoid drive-by reformatting unrelated code in the same PR.

## Tests

- Add tests for new behavior when there's a reasonable place to put them.
- Update tests that the change breaks rather than deleting them; if behavior is genuinely deprecated, document why in the PR.

## Documentation

- Update the README or docs site (`documentation/`) when public behavior changes.
- New features that are reachable from the public API need at least a one-paragraph note.

## Areas that need help

- Binding proofs to the miner address ([#1](https://github.com/cryptuon/evmore/issues/1))
- A benchmark and analysis of KeccakCollision ([#6](https://github.com/cryptuon/evmore/issues/6))
- Safer deploy scripts ([#7](https://github.com/cryptuon/evmore/issues/7)) and faster supply-cap tests ([#8](https://github.com/cryptuon/evmore/issues/8))
- Security review of `contracts/`

## Code of conduct

This project follows the [Cryptuon code of conduct](https://github.com/cryptuon/.github/blob/main/CODE_OF_CONDUCT.md).

## Questions

Ask in [Discussions (Q&A)](https://github.com/cryptuon/evmore/discussions) if you're unsure about:

- Whether a contribution is in scope
- How to set up the development environment
- Architecture or design decisions
- Whether a feature is planned

Reaching the maintainers privately: **contact@cryptuon.com**. For security issues, see [SECURITY.md](SECURITY.md).
