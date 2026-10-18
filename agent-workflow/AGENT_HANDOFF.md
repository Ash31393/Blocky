# Agent Handoff — Blocky

## Current objective
- **Project:** Blocky — Crypto Analytics ETL (`data/etl/`, `labs/sql/`) & Web3 / Solidity Smart Contract Lab (`labs/solidity/`)
- **Task:** Deploy first ERC-20 smart contract (`labs/solidity/BlockyToken.sol`) to Ethereum Sepolia (`Chain ID: 11155111`) using Python (`labs/solidity/deploy_token.py`), after installing the Cursor multi-agent learning framework.
- **Working branch / HEAD:** `feature/web3-solidity-lab` @ `3effe17` (branched from `dev` @ `830f1bf`)
- **Diff baseline:** `dev` (`830f1bf`)
- **Last documentation checkpoint:** 2026-10-18 (Migrated to Cursor Agent Framework; archived legacy instructions in `archaic/`)

## Progress by evidence
| Item | Status | Evidence |
|---|---|---|
| BTC + ETH ETL (`data/etl/init_schema.py`, `fetch_prices.py`) | COMMITTED & MERGED | Merged PR #7 (`830f1bf`) into `dev`; verified `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; SQLite `assets` has ETH (`1`) and BTC (`2`) |
| SQL Analytics Lab 01 (`labs/sql/01..05_*.sql`) | COMMITTED & PUSHED | Branch `feature/labs-sql-01` @ `5d0c134`; Exercises 1–4 verified in DBeaver 26.2.2 |
| `labs/solidity/BlockyToken.sol` (ERC-20 contract) | COMMITTED | Commit `3effe17`; compiled via `py-solc-x` (`solc 0.8.20`) into `7984 hex chars` of bytecode |
| `labs/solidity/deploy_token.py` (Python Web3 deployer) | COMMITTED & EXECUTED | Commit `3effe17`; connected to Sepolia (`Chain ID: 11155111`), derived wallet `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38`, signed tx |
| Sepolia Deployment Transaction | BLOCKED ON GAS (`0 SepoliaETH`) | RPC returned `{'code': -32003, 'message': 'insufficient funds for gas * price + value: have 0 want 121702311'}` |
| Cursor Agent Framework Integration | APPLIED | Installed `AGENTS.md`, `.cursor/agents/`, `.cursor/rules/`, `agent-workflow/*`; archived older docs in `archaic/` |

## Decisions and rationale
- **Guided learning + agent-workflow documentation:** Main agent teaches in bite-sized pasteable steps; user executes commands and verifies output.
- **Archive legacy instruction trees (`archaic/`):** Moved `oldInstructions/`, `CODING_STUDY_GUIDE_HANDOFF.md`, pre-framework `agent-workflow/` backups, and the staging `cursor-agent-framework/` copy into `archaic/` so root and `agent-workflow/` remain clean and canonical.
- **IDE-native Solidity workflow (`web3.py` + `py-solc-x`):** User chose to compile and deploy `.sol` files directly inside Cursor/VS Code via Python rather than leaving the IDE for browser Remix.
- **Windows `solcx.compile_files` over `compile_source`:** On Windows, `solcx.compile_source` pipes source via `<stdin>` (`-`) which passes 0 bytes to `solc.exe`; `solcx.compile_files([SOL_PATH], ...)` reads the file from disk reliably.
- **Secret protection:** `.env` is in `.gitignore` and `deploy_token.py` uses `getpass.getpass()` so private keys are never echoed or committed.

## Changed files and impacts
- `AGENTS.md` — Root instructions for the Main Development Agent.
- `.cursor/agents/*.md` — 5 read-only specialist agent definitions (`technical-writer`, `analogy-writer`, `multi-language-educator`, `test-analyst`, `handoff-writer`).
- `.cursor/rules/*.mdc` — Always-applied rules (`git-workflow.mdc`, `professional-standards.mdc`).
- `agent-workflow/*` — Canonical 10-file workflow suite (`WORKFLOW_SETTINGS.yaml`, `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md`, `TECHNICAL_WALKTHROUGH.md`, `BEGINNER_EXPLANATIONS.md`, `MULTI_LANGUAGE_COMPARISONS.md`, `TEST_REPORT.md`, etc.), preserving Blocky's learning history.
- `archaic/` — Consolidated archive of all legacy instruction files (`oldInstructions/`, `CODING_STUDY_GUIDE_HANDOFF.md`, `agent-workflow-pre-framework-2026-10-18/`, `cursor-agent-framework/`).

## Concepts covered
- **Explained:** EVM L1 (`Ethereum Sepolia`) vs. L2 Rollup testnets (`Base Sepolia`, `Arbitrum Sepolia`, `Metis Sepolia`); Native gas token (`SepoliaETH`) vs. ERC-20 smart-contract tokens (`LINK`, `BLOCKY`); JSON-RPC URL & Chain ID (`11155111`) replay protection; Public Address (20 bytes) vs. Private Key (32 bytes); Solidity state variables, `uint256` fixed-point decimals (`18`), `mapping(address => uint256)`, `event Transfer`, `constructor`, `msg.sender`, and `require(...)`.
- **Practiced:** Creating `BlockyToken.sol` and `deploy_token.py`, debugging Windows `solcx.compile_files`, connecting to Sepolia RPC (`11155111`), and signing a deployment transaction with `eth_account`.

## Risks / blockers
- **Wallet `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` currently has `0 SepoliaETH`:** Chainlink faucet dripped `25 LINK` (ERC-20) but requires Mainnet LINK to drip native `SepoliaETH`. User needs a free native `SepoliaETH` drip (e.g., Google Cloud Web3 Sepolia Faucet or PK910 PoW Faucet) before `send_raw_transaction` can pay the `121,702,311 wei` gas fee.

## Next small action
1. Claim free native `SepoliaETH` for `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` (or switch `RPC_URL`/`CHAIN_ID` to one of the testnets where native gas tokens were already dripped, such as Metis Sepolia or Avalanche Fuji), then re-run:
   ```powershell
   uv run python labs/solidity/deploy_token.py
   ```

## Checkpoint history
| Date | Branch / Revision | Meaningful change | Docs updated | Evidence |
|---|---|---|---|---|
| 2026-10-14 | `feature/etl-btc` → `dev` (`830f1bf`) | Added BTC seed (`id=2`) & multi-asset `fetch_prices.py`; repaired local SQLite `assets` table | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; `v_price_trends` verified |
| 2026-10-15 | `feature/labs-sql-01` (`5d0c134`) | Created SQL Lab 01 (`01_fundamentals.sql` – `05_query_performance.sql`) | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | DBeaver 26.2.2 screenshots (Exercises 1–4) |
| 2026-10-16 | `feature/web3-solidity-lab` (`3effe17`) | Added `BlockyToken.sol` & `deploy_token.py`; compiled & connected to Sepolia (`11155111`) | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | Terminal output: `Bytecode length: 7984 hex chars`, `Connected to Sepolia RPC: True` |
| 2026-10-18 | `feature/web3-solidity-lab` (working tree) | Installed Cursor Agent Framework (`AGENTS.md`, `.cursor/`, `agent-workflow/`); archived old docs into `archaic/` | All `agent-workflow/*.md` files | File inspection & `git status` |
