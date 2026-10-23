# Test Analyst Report

> Only verified test executions count as passes. Read-only review may still propose tests.

## Checkpoint
- **Project / branch / revision:** Blocky / `feature/web3-solidity-lab` / `3effe17` (+ working tree `labs/solidity/read_token.py`)
- **Environment:** Windows 10 (`10.0.26200`), PowerShell, Python `3.14.7` via `uv` `.venv` (`web3==8.0.0`, `py-solc-x==2.0.5`, `solc==0.8.20`)
- **Test scope:** Multi-asset ETL verification (`data/etl/`), SQLite schema integrity, Solidity compilation + live Sepolia RPC deployment (`deploy_token.py`), and live ERC-20 read verification (`read_token.py`)

| Test / command | Expected result | Observed result | Status | Evidence |
|---|---|---|---|---|
| `.\.venv\Scripts\python.exe data\etl\init_schema.py` | Seeds ETH (`1`) and BTC (`2`) in `assets`; 0 orphan rows in `price_daily` | `assets` has `[(1, 'ETH', ...), (2, 'BTC', ...)]`; orphan count = `0`; `v_price_trends` has 61 ETH + 34 BTC rows | **PASS** | Verified 2026-10-14 after DB backup |
| `.\.venv\Scripts\python.exe data\etl\fetch_prices.py` | Fetches 30-day market chart for ETH and BTC and upserts into `price_daily` | Printed `ETH: wrote 31 rows` and `BTC: wrote 31 rows` | **PASS** | User terminal output (PR #7, merged `830f1bf`) |
| `uv run python labs/solidity/deploy_token.py` (with `compile_source`) | Compile `BlockyToken.sol` | `solcx.exceptions.ContractsNotFound` (`<stdin>` empty on Windows pipe) | **FAIL (FIXED)** | User terminal traceback 2026-10-16; fixed by switching to `solcx.compile_files([SOL_PATH], ...)` |
| `uv run python labs/solidity/deploy_token.py` (with `0.05 SepoliaETH` gas) | Compile `BlockyToken.sol`, connect to Sepolia (`11155111`), sign & deploy contract | `Deploying from wallet: 0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38 (Balance: 0.05 SepoliaETH)`<br>`Transaction sent! ... (tx: 52e025859146b07dee651a24b582d032ea5d930b34d7ccda63449a4083f770a1)`<br>`Deployed! BlockyToken address: 0x39e1B4440B08122Cc54772c2181899A86b03569f` | **PASS** | User terminal output 2026-10-18 03:32 AM + Etherscan screenshots |
| `uv run python labs/solidity/read_token.py` | Query `name()`, `symbol()`, `decimals()`, and `balanceOf(WALLET_ADDRESS)` via `.call()` on live Sepolia contract | `Token: Blocky Token (BLOCKY) \| Decimals: 18`<br>`Raw uint256 balance on-chain: 1000000000000000000000000`<br>`Human-readable balance:       1,000,000.00 BLOCKY` | **PASS** | User terminal output 2026-10-18 06:22 AM |
| `uv run python labs/solidity/transfer_token.py` | Scale `250 BLOCKY` by $10^{18}$, build & sign Sepolia `transfer(to, amount)` tx, wait for receipt, and verify updated balances | Sent `250 BLOCKY` (`250000000000000000000` raw units) to `0x1111111111111111111111111111111111111111`; confirmed in Block `#11959825` (Gas: `141629`, tx `0xf0ea15d9...88b9fad`); Sender: `999,750.00 BLOCKY`, Recipient: `250.00 BLOCKY` | **PASS** | User terminal output 2026-10-22 |
| `uv run python labs/solidity/read_token.py` (post-transfer SQLite upsert) | Read `BlockyToken` + `Chainlink LINK` balances and upsert into `wallet_balances` via `ON CONFLICT(wallet_address, token_address) DO UPDATE` | `Saved 2 on-chain balances to SQLite: [('BLOCKY', 999750.0, '0x39e1B4440B08122Cc54772c2181899A86b03569f'), ('LINK', 25.0, '0x779877A7B0D9E8603169DdbD7836e478b4624789')]` | **PASS** | User terminal output 2026-10-22 |

## Reproduction notes
- **Windows `py-solc-x` stdin bug:** Calling `solcx.compile_source(SOL_PATH.read_text(), ...)` invokes `solc.exe --combined-json abi,bin -` which fails to receive stdin bytes on Windows Python 3.14. Passing file paths via `solcx.compile_files([SOL_PATH], ...)` resolves the issue completely.
- **Public address vs. Private key validation:** Passing a 20-byte public address to `w3.eth.account.from_key()` raises `ValidationError: Unexpected private key length: Expected 32, but got 20 bytes`. Passing the 32-byte private key succeeds.
- **Read-only `.call()` vs. signed `.build_transaction()`:** `read_token.py` executes `eth_call` against the Sepolia RPC node using only public addresses, whereas `transfer_token.py` requires `chainId`, `nonce`, private-key signing, and SepoliaETH gas (`141,629` gas used).
- **Composite PK Upsert & `uint256` SQLite Overflow Prevention:** `wallet_balances` uses `PRIMARY KEY (wallet_address, token_address)` and stores `raw_balance` as `TEXT` (`"999750000000000000000000"`). Re-running `read_token.py` after transferring `250 BLOCKY` updated the existing `BLOCKY` row in place (`1000000.0` -> `999750.0`) without duplicating rows or overflowing SQLite's 64-bit signed `INTEGER` limit.
