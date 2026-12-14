# CLAUDE.md

Read [AGENTS.md](AGENTS.md) first. It has the commands CI runs, the repository layout, conventions, what not to touch and how to pick work. This file only adds Claude-specific notes.

- Status: experimental and unaudited. Do not describe the contracts as production-ready, memory-hard or ASIC-resistant. See README "Security" and "Limitations" and the open issues #1-#4.
- Never run the `scripts/deploy_stage*.py` scripts or anything else that targets a public network. Use `uv run --locked ape test` (local Hardhat) or `uv run python scripts/deploy_testnet.py`.
- If tests fail with "invalid opcode", check that `ape-config.yaml` still sets `evm_version: cancun` for both `vyper` and `hardhat`.
- Dashboard: `frontend/` (Vue 3) and `backend/` (Rust axum) are packaged together by `Dockerfile` + `captain-definition`. See `docs/DASHBOARD.md` for the endpoints and environment variables.
