# AGENTS.md

Notes for coding agents (and humans) working on EVMORE, an experimental fixed-supply ERC-20 written in Vyper that is issued only through on-chain-verified proof-of-work (KeccakCollision).

## Commands

These are the commands `.github/workflows/ci.yml` runs:

```sh
npm ci                                   # Hardhat (local EVM used by ape-hardhat)
uv sync --locked                         # Python env: vyper, eth-ape, ape-vyper, ape-hardhat
uv run --locked ape compile              # compile contracts/
uv run --locked ape test                 # full test suite (starts a Hardhat node)
uv run --locked ape test tests/test_evmore.py -k mining   # a subset
uv run --no-sync mkdocs build --strict -f documentation/mkdocs.yml   # docs
```

Python 3.12+ and Node 20+. Hardhat and Vyper both run on the `cancun` EVM (`ape-config.yaml`). Vyper 0.4.x emits Cancun opcodes, so do not remove that setting.

Not in CI (see issue #11):

```sh
cd backend && cargo build            # Rust dashboard API
cd frontend && npm ci && npm run build
```

## Layout

- `contracts/EvmoreToken.vy`: ERC-20 plus mining (proof submission, epochs, halving, difficulty), owner functions and dormant bridge hooks.
- `contracts/KeccakCollisionVerifier.vy`: the validity rule for a proof.
- `contracts/EVMOREBridge.vy`, `contracts/bridges/`: roadmap bridge contracts. They are not deployed, and only tests for the token touch them.
- `scripts/generate_mining_solution.py`: the solver that the tests use. `scripts/mining/`: reference miner and pool. `scripts/deploy_*.py`: deployment scripts (see "Do not touch").
- `tests/`: ape/pytest tests. `test_security_fixes.py` has `close_genesis_epoch` / `advance_and_close_epoch` helpers. Note that an epoch only closes when a proof arrives at least `TARGET_BLOCK_TIME` after the last one; `chain.mine()` alone never closes it.
- `backend/`: Rust (axum + alloy) dashboard API. `frontend/`: Vue 3 dashboard. `website/`: older copy of the marketing site (the live one is `cryptuon/evmore-cryptuon-com`).
- `documentation/`: MkDocs site published at https://docs.cryptuon.com/evmore/. `docs/`: internal and historical notes, some of them out of date (#12).

## Conventions

- Every contract change needs a test in `tests/` that exercises the behaviour through a deployed contract.
- Match revert reasons exactly in tests (`pytest.raises(Exception, match="...")`). Remember that the verifier check runs before the uniqueness check in `submitProof`.
- Use keyword arguments for struct and event construction in new Vyper code (#9).
- Tests use only the Hardhat test mnemonic accounts. Never add real private keys, RPC URLs or API keys to the repo.
- Keep GitHub Actions pinned by commit SHA.

## Do not touch

- **Never deploy to mainnet** or any public network from an agent session, and never run `scripts/deploy_stage1.py` / `deploy_stage2.py`. They currently target Ethereum and Polygon mainnet (#7).
- README "Limitations" and "Security" statements. Do not add hardness, security or economic claims unless a test or benchmark in the repo backs them.
- `uv.lock` and `package-lock.json` beyond what your change needs.
- `Dockerfile`, `captain-definition` and the dashboard deployment, unless the issue is about them.
- Owner and bridge powers in `EvmoreToken.vy` (#2) and the reward rule (#3) are open design decisions. Follow the linked RFC rather than choosing a design yourself.

## Picking work

- Issues labelled [`agent-ready`](https://github.com/cryptuon/evmore/issues?q=is%3Aissue+is%3Aopen+label%3Aagent-ready) name the files involved and list "Done when" criteria.
- All open work is on the roadmap board: https://github.com/orgs/cryptuon/projects/1
- Comment on the issue to claim it, keep each PR to one issue, and link it with `Fixes #N`.
- See `CONTRIBUTING.md` and https://github.com/cryptuon/.github/blob/main/CONTRIBUTING.md.
