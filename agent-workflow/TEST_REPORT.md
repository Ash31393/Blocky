# Test Analyst Report

> Only verified test executions count as passes. Read-only review may still propose tests.

## Checkpoint
- **Project / branch / revision:** Blocky / `feature/web3-solidity-lab` / `3effe17`
- **Environment:** Windows 10 (`10.0.26200`), PowerShell, Python `3.14.7` via `uv` `.venv` (`web3==8.0.0`, `py-solc-x==2.0.5`, `solc==0.8.20`)
- **Test scope:** Multi-asset ETL verification (`data/etl/`), SQLite schema integrity, and Solidity compilation + Sepolia RPC deployment check (`labs/solidity/`)

| Test / command | Expected result | Observed result | Status | Evidence |
|---|---|---|---|---|
| `.\.venv\Scripts\python.exe data\etl\init_schema.py` | Seeds ETH (`1`) and BTC (`2`) in `assets`; 0 orphan rows in `price_daily` | `assets` has `[(1, 'ETH', ...), (2, 'BTC', ...)]`; orphan count = `0`; `v_price_trends` has 61 ETH + 34 BTC rows | **PASS** | Verified 2026-10-14 after DB backup |
| `.\.venv\Scripts\python.exe data\etl\fetch_prices.py` | Fetches 30-day market chart for ETH and BTC and upserts into `price_daily` | Printed `ETH: wrote 31 rows` and `BTC: wrote 31 rows` | **PASS** | User terminal output (PR #7, merged `830f1bf`) |
| `uv run python labs/solidity/deploy_token.py` (with `compile_source`) | Compile `BlockyToken.sol` | `solcx.exceptions.ContractsNotFound` (`<stdin>` empty on Windows pipe) | **FAIL (FIXED)** | User terminal traceback 2026-10-16; fixed by switching to `solcx.compile_files([SOL_PATH], ...)` |
| `uv run python labs/solidity/deploy_token.py` (with `compile_files` + testnet key) | Compile `BlockyToken.sol`, connect to Sepolia (`11155111`), derive account, broadcast deploy tx | `Compiled BlockyToken.sol! Bytecode length: 7984 hex chars`<br>`Connected to Sepolia RPC: True (Chain ID: 11155111)`<br>`Deploying from wallet: 0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38 (Balance: 0 SepoliaETH)`<br>`Web3RPCError: insufficient funds for gas * price + value: have 0 want 121702311` | **PARTIAL PASS (Blocked on Faucet Gas)** | User terminal output 2026-10-16 04:59 AM |

## Reproduction notes
- **Windows `py-solc-x` stdin bug:** Calling `solcx.compile_source(SOL_PATH.read_text(), ...)` invokes `solc.exe --combined-json abi,bin -` which fails to receive stdin bytes on Windows Python 3.14. Passing file paths via `solcx.compile_files([SOL_PATH], ...)` resolves the issue completely.
- **Public address vs. Private key validation:** Passing a 20-byte public address to `w3.eth.account.from_key()` raises `ValidationError: Unexpected private key length: Expected 32, but got 20 bytes`. Passing the 32-byte private key succeeds.

## Interpretation and learning
- Compilation, ABI/bytecode extraction, JSON-RPC connection (`Chain ID: 11155111`), private-key signing, and raw transaction broadcast all succeeded in code.
- The RPC error `-32003: insufficient funds for gas * price + value: have 0 want 121702311` comes from the Sepolia node rejecting the signed transaction because wallet `0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38` currently holds `0 SepoliaETH` (only `25 LINK` ERC-20 tokens were dripped by the Chainlink faucet).

## Coverage gaps / next suggested tests
- Add a pre-flight check in `deploy_token.py` (`if balance_eth == 0:`) so the script prints a friendly faucet reminder instead of a raw `Web3RPCError` traceback when gas balance is `0`.
- Later: add `pytest` unit tests for `data/etl/` using an in-memory SQLite connection (`:memory:`).
