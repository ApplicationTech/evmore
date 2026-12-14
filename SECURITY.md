# Security Policy

## Reporting a vulnerability

Please do **not** open a public issue for security problems.

1. **Preferred:** use GitHub private vulnerability reporting. Open the repository's **Security** tab and click **Report a vulnerability** (https://github.com/cryptuon/evmore/security/advisories/new).
2. **Fallback:** email **contact@cryptuon.com** with "SECURITY: evmore" in the subject.

We aim to acknowledge reports within 3 working days.

Please include:

- A description of the issue and its impact (for example: unauthorised minting, stolen rewards, frozen funds, broken supply cap)
- A reproduction, ideally an ape/pytest test against the local Hardhat node
- The commit you tested
- Any mitigation you have identified

## Scope

In scope: the Vyper contracts in `contracts/`, the mining and deployment scripts in `scripts/`, and the dashboard (`backend/`, `frontend/`).

Already known and tracked in public, so no private report is needed: front-running of unbound proofs (#1), the owner's bridge-mint and pause powers (#2), Sybil reward splitting (#3) and the difficulty retarget (#4).

Out of scope: vulnerabilities in third-party dependencies (Vyper, ape, Hardhat, alloy), which should be reported upstream, and problems caused by misconfigured deployments.

## Status

The contracts are experimental and have not been audited. No official deployment exists on any mainnet. Fixes go to `main`; there are no maintained release branches.

## Coordinated disclosure

We will work with you on a fix and a disclosure date, and credit you in the advisory unless you prefer otherwise. Please test only on a local node or a testnet, never against other people's funds. There is no bug bounty.
