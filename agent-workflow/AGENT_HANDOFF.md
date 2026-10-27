# Agent Handoff — Blocky

## Current objective
- **Project:** Blocky — Crypto Analytics ETL (`data/etl/`, `labs/sql/`), Web3 / Solidity Smart Contract Lab (`labs/solidity/`), & Applied Cryptography Lab (`labs/crypto/`)
- **Task:** Completed Lab 02 (ERC-20 deployment, signed `transfer()`, and SQLite `wallet_balances` sync) and Lab 03 (`labs/crypto/01_hashing_and_selectors.py`, `02_keys_and_signatures.py`, `03_merkle_tree.py` with Haskell comparisons), all merged into `dev`.
- **Working branch / HEAD:** `dev` (merged `feature/web3-solidity-lab` and `feature/crypto-python-haskell`)
- **Diff baseline:** `dev`
- **Last documentation checkpoint:** 2026-10-27 (Lab 03 Applied Cryptography verified & merged to `dev`)

## Progress by evidence
| Item | Status | Evidence |
|---|---|---|
| BTC + ETH ETL (`data/etl/init_schema.py`, `fetch_prices.py`) | COMMITTED & MERGED | Merged PR #7 (`830f1bf`) into `dev`; verified `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; SQLite `assets` has ETH (`1`) and BTC (`2`) |
| SQL Analytics Lab 01 (`labs/sql/01..05_*.sql`) | COMMITTED & PUSHED | Branch `feature/labs-sql-01` @ `5d0c134`; Exercises 1–4 verified in DBeaver 26.2.2 |
| `labs/solidity/BlockyToken.sol` (ERC-20 contract) | COMMITTED & DEPLOYED | Deployed to Sepolia at `0x39e1B4440B08122Cc54772c2181899A86b03569f` & imported into MetaMask |
| `labs/solidity/deploy_token.py` (Python Web3 deployer) | EXECUTED & VERIFIED | Deployed from `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` (`0.05 SepoliaETH`), tx `0x52e025859146b07dee651a24b582d032ea5d930b34d7ccda63449a4083f770a1` |
| `labs/solidity/read_token.py` (Python ERC-20 reader + SQLite ETL) | EXECUTED & VERIFIED | Synced on-chain `BLOCKY` (`0x39e1B4...03569f`) and `LINK` (`0x779877...24789`) for `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` into `wallet_balances` via `ON CONFLICT DO UPDATE`; updated post-transfer balance from `1000000.0` to `999750.0` `BLOCKY` and `25.0` `LINK` |
| `labs/solidity/transfer_token.py` (On-chain ERC-20 `transfer`) | EXECUTED & VERIFIED | Sent `250 BLOCKY` (`250000000000000000000` raw units) to `0x1111111111111111111111111111111111111111` on Sepolia; confirmed in Block `#11959825` (tx `0xf0ea15d9fabc0fce660b60f2c16a01f0b60bedfa171578c8e56506c2988b9fad`), verified `999,750.00 BLOCKY` sender / `250.00 BLOCKY` recipient |
| `labs/crypto/01_hashing_and_selectors.py` (SHA-256, Keccak-256, ABI selectors & raw storage slot read) | EXECUTED & VERIFIED | Computed selectors (`0x06fdde03`, `0x70a08231`, `0xa9059cbb`) and calculated `balanceOf` slot `0x46986073...`, reading `999,750.00 BLOCKY` directly via `eth_getStorageAt` without ABI |
| `labs/crypto/02_keys_and_signatures.py` (`secp256k1` key derivation & ECDSA `ecrecover`) | EXECUTED & VERIFIED | Derived 64-byte public key and last-20-byte Keccak address matching `w3.eth.account.from_key()` (`Exact Match? True`), and recovered signer from `(v, r, s)` signature (`Proven Authentic Signer? True`) |
| `labs/crypto/03_merkle_tree.py` (Keccak-256 Merkle Tree & inclusion proof) | EXECUTED & VERIFIED | Built 4-leaf Merkle tree (`root: 0xdcf68923...`), verified 2-sibling inclusion proof (`Valid Proof? True`), and verified tamper detection (`Matches Block Root? False`) |
| Cursor Agent Framework Integration | APPLIED | Installed `AGENTS.md`, `.cursor/agents/`, `.codex/agents/`, `.cursor/rules/`, `agent-workflow/*`; archived older docs in `archaic/` |

## Decisions and rationale
- **Guided learning + agent-workflow documentation:** Main agent teaches in bite-sized pasteable steps; user executes commands and verifies output.
- **Archive legacy instruction trees (`archaic/`):** Moved `oldInstructions/`, `CODING_STUDY_GUIDE_HANDOFF.md`, pre-framework `agent-workflow/` backups, and the staging `cursor-agent-framework/` copy into `archaic/`.
- **IDE-native Solidity workflow (`web3.py` + `py-solc-x`):** Compiled, deployed, and read `BlockyToken.sol` directly inside Cursor via Python (`deploy_token.py` and `read_token.py`).

## Concepts covered
- **Explained & Practiced:** EVM L1 vs. L2 Rollups; Native gas (`SepoliaETH`) vs. ERC-20 tokens (`LINK`, `BLOCKY`); JSON-RPC URL & Chain ID (`11155111`); Public Address (20 bytes) vs. Private Key (32 bytes); Solidity state variables, `uint256` fixed-point decimals (`18`), `mapping(address => uint256)`, `event Transfer`, `constructor`, `msg.sender`, and `require(...)`; `call()` (free read-only query) vs. `send_raw_transaction()` (signed state-changing transaction); reusable `ERC20_ABI`.

## Risks / blockers
- None! All components of the first Solidity ERC-20 lab are tested and verified.

## Next small action
1. Execute `labs/solidity/transfer_token.py` to test an on-chain state-changing `transfer()` of `BLOCKY` tokens on Sepolia and re-sync `wallet_balances` in SQLite (`labs/solidity/read_token.py` already verified saving `BLOCKY` and `LINK` to `blocky_analytics.db`).
2. Commit our work on `feature/web3-solidity-lab` and move to the next milestone.

## Future Learning Roadmap (Queued Topics)
- **Lab 03 — Applied Cryptography in Python (`labs/crypto/`):**
  - Use Python's already-installed Web3 crypto primitives (`eth-keys`, `eth-hash` / `pycryptodome`, `hashlib`, and `cryptography`) to build a hands-on cryptography lab tied directly to Blocky:
    1. **Hashing & Integrity:** SHA-256 (Bitcoin) vs. Keccak-256 (Ethereum), computing 4-byte ABI function selectors (`keccak256("transfer(address,uint256)")[:4]`), and calculating exact EVM storage slot hashes for `mapping(address => uint256)`.
    2. **Asymmetric Key Derivation (`secp256k1`):** Generate a 32-byte private key from scratch, multiply by the elliptic curve generator point $G$ to get the 64-byte public key, and hash + slice the last 20 bytes to reproduce your exact MetaMask address (`0x92Baa...Cf7D38`) mathematically.
    3. **Digital Signatures (ECDSA) & Merkle Trees:** Sign a message with $(r, s, v)$, recover the signer address with `ecrecover` (without ever seeing the private key), and build a Merkle Tree proof like Ethereum blocks and NFT allowlists use.
- **Lab 04 — Pure Math, Cryptography & Smart Contract Verification in Haskell (`labs/haskell/`):**
  - Enable `haskell: true` in `agent-workflow/WORKFLOW_SETTINGS.yaml` when starting the Cryptography & Formal Math labs so `multi-language-educator` includes Haskell comparisons.
  - Where Haskell shines in Blocky:
    1. **Pure Mathematical Functions:** Expressing cryptographic primitives (modular arithmetic, finite fields $\mathbb{F}_p$, elliptic curve point addition, and recursive Merkle Trees) where Haskell code reads almost identically to the math notation.
    2. **State Machines & Type-Safe Ledgers:** Modeling token transfers and UTXO/account ledgers using Algebraic Data Types (`data`, `Either`, `Maybe`) where invalid states (like negative balances or integer overflows) are impossible by type signature—the exact philosophy behind Cardano/Plutus and formal EVM verification tools (like Kontrol / Act / Halmos).

## Checkpoint history
| Date | Branch / Revision | Meaningful change | Docs updated | Evidence |
|---|---|---|---|---|
| 2026-10-14 | `feature/etl-btc` → `dev` (`830f1bf`) | Added BTC seed (`id=2`) & multi-asset `fetch_prices.py`; repaired local SQLite `assets` table | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | `ETH: wrote 31 rows` / `BTC: wrote 31 rows`; `v_price_trends` verified |
| 2026-10-15 | `feature/labs-sql-01` (`5d0c134`) | Created SQL Lab 01 (`01_fundamentals.sql` – `05_query_performance.sql`) | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md` | DBeaver 26.2.2 screenshots (Exercises 1–4) |
| 2026-10-18 | `feature/web3-solidity-lab` (`3effe17`) | Deployed `BlockyToken.sol` (`0x39e1B4...03569f`) & verified on-chain reads with `read_token.py` | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md`, `TECHNICAL_WALKTHROUGH.md`, `TEST_REPORT.md` | Terminal output: `1,000,000.00 BLOCKY` |
| 2026-10-22 | `feature/web3-solidity-lab` (`176745f`) | Executed signed on-chain `transfer()` via `transfer_token.py` and re-synced post-transfer balances to SQLite `wallet_balances` via `read_token.py` | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md`, `TECHNICAL_WALKTHROUGH.md`, `BEGINNER_EXPLANATIONS.md`, `MULTI_LANGUAGE_COMPARISONS.md`, `TEST_REPORT.md` | Block `#11959825`, tx `0xf0ea15d9...88b9fad` (`999,750.00 BLOCKY` sender / `250.00 BLOCKY` recipient); SQLite `wallet_balances`: `[('BLOCKY', 999750.0, ...), ('LINK', 25.0, ...)]` |
| 2026-10-27 | `feature/crypto-python-haskell` -> `dev` | Completed Lab 03 Applied Cryptography (`01_hashing_and_selectors.py`, `02_keys_and_signatures.py`, `03_merkle_tree.py`) + Ruff clean + merged to `dev` | `AGENT_HANDOFF.md`, `CODE_WALKTHROUGH.md`, `TECHNICAL_WALKTHROUGH.md`, `BEGINNER_EXPLANATIONS.md`, `MULTI_LANGUAGE_COMPARISONS.md`, `TEST_REPORT.md` | Raw storage read `999,750.00 BLOCKY` at slot `0x46986073...`; key/signature match `True`; Merkle proof `True` / tamper `False` |
