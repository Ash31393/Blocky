# Agent Handoff — Blocky

## Current objective
- **Project:** Blocky — Crypto Analytics ETL (`data/etl/`, `labs/sql/`) & Web3 / Solidity Smart Contract Lab (`labs/solidity/`)
- **Task:** Completed Lab 02 Part 1 (Wrote, compiled, deployed `BlockyToken.sol` to Sepolia at `0x39e1B4440B08122Cc54772c2181899A86b03569f`, imported into MetaMask, and verified on-chain state from Python via `labs/solidity/read_token.py`).
- **Working branch / HEAD:** `feature/web3-solidity-lab` @ `3effe17` (with uncommitted `labs/solidity/read_token.py` and Cursor Agent Framework files)
- **Diff baseline:** `dev` (`830f1bf`)
- **Last documentation checkpoint:** 2026-10-18 (`read_token.py` verified against live Sepolia contract)

## Progress by evidence
| Item | Status | Evidence |
|---|---|---|
| BTC + ETH ETL (`data/etl/init_schema.py`, `fetch_prices.py`) | COMMITTED & MERGED | Merged PR #7 (`830f1bf`) into `dev`; verified `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; SQLite `assets` has ETH (`1`) and BTC (`2`) |
| SQL Analytics Lab 01 (`labs/sql/01..05_*.sql`) | COMMITTED & PUSHED | Branch `feature/labs-sql-01` @ `5d0c134`; Exercises 1–4 verified in DBeaver 26.2.2 |
| `labs/solidity/BlockyToken.sol` (ERC-20 contract) | COMMITTED & DEPLOYED | Commit `3effe17`; deployed to Sepolia at `0x39e1B4440B08122Cc54772c2181899A86b03569f` & imported into MetaMask |
| `labs/solidity/deploy_token.py` (Python Web3 deployer) | EXECUTED & VERIFIED | Deployed from `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` (`0.05 SepoliaETH`), tx `0x52e025859146b07dee651a24b582d032ea5d930b34d7ccda63449a4083f770a1` |
| `labs/solidity/read_token.py` (Python ERC-20 reader) | EXECUTED & VERIFIED | Printed `Token: Blocky Token (BLOCKY) | Decimals: 18`, `Raw uint256 balance on-chain: 1000000000000000000000000`, `Human-readable balance: 1,000,000.00 BLOCKY` |
| Cursor Agent Framework Integration | APPLIED | Installed `AGENTS.md`, `.cursor/agents/`, `.cursor/rules/`, `agent-workflow/*`; archived older docs in `archaic/` |

## Decisions and rationale
- **Guided learning + agent-workflow documentation:** Main agent teaches in bite-sized pasteable steps; user executes commands and verifies output.
- **Archive legacy instruction trees (`archaic/`):** Moved `oldInstructions/`, `CODING_STUDY_GUIDE_HANDOFF.md`, pre-framework `agent-workflow/` backups, and the staging `cursor-agent-framework/` copy into `archaic/`.
- **IDE-native Solidity workflow (`web3.py` + `py-solc-x`):** Compiled, deployed, and read `BlockyToken.sol` directly inside Cursor via Python (`deploy_token.py` and `read_token.py`).

## Concepts covered
- **Explained & Practiced:** EVM L1 vs. L2 Rollups; Native gas (`SepoliaETH`) vs. ERC-20 tokens (`LINK`, `BLOCKY`); JSON-RPC URL & Chain ID (`11155111`); Public Address (20 bytes) vs. Private Key (32 bytes); Solidity state variables, `uint256` fixed-point decimals (`18`), `mapping(address => uint256)`, `event Transfer`, `constructor`, `msg.sender`, and `require(...)`; `call()` (free read-only query) vs. `send_raw_transaction()` (signed state-changing transaction); reusable `ERC20_ABI`.

## Risks / blockers
- None! All components of the first Solidity ERC-20 lab are tested and verified.

## Next small action
1. Optional 1-line experiment in `read_token.py` (reading Chainlink's `LINK` token alongside `BLOCKY` using the exact same `ERC20_ABI`), OR commit our work on `feature/web3-solidity-lab` and move to the next Web3 milestone (sending an on-chain `transfer()`, minting an **ERC-721 NFT**, or building a **DeFi Staking Vault**).

## Checkpoint history
| Date | Branch / Revision | Meaningful change | Docs updated | Evidence |
|---|---|---|---|---|
| 2026-10-14 | `feature/etl-btc` → `dev` (`830f1bf`) | Added BTC seed (`id=2`) & multi-asset `fetch_prices.py`; repaired local SQLite `assets` table | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; `v_price_trends` verified |
| 2026-10-15 | `feature/labs-sql-01` (`5d0c134`) | Created SQL Lab 01 (`01_fundamentals.sql` – `05_query_performance.sql`) | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | DBeaver 26.2.2 screenshots (Exercises 1–4) |
| 2026-10-18 | `feature/web3-solidity-lab` (`3effe17`) | Deployed `BlockyToken.sol` (`0x39e1B4...03569f`) & verified on-chain reads with `read_token.py` | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md`, `TECHNICAL_WALKTHROUGH.md`, `TEST_REPORT.md` | Terminal output: `1,000,000.00 BLOCKY` |
