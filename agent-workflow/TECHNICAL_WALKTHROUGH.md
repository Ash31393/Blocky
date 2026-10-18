# Technical Walkthrough

> Detailed, line-by-line analysis of *real* project code. No arbitrary length cap.

---

### Topic / symbol: `BlockyToken` (Minimal ERC-20 Smart Contract)
- **Source path:** `labs/solidity/BlockyToken.sol`
- **Function/class:** `contract BlockyToken` (`constructor`, `transfer`)
- **Git revision or diff baseline:** `3effe17` on `feature/web3-solidity-lab`
- **Code status:** Applied & Compiled (`solc 0.8.20`, bytecode length `7984` hex chars); on-chain deployment pending testnet gas

#### Purpose and context
`BlockyToken.sol` implements a standard-compatible ERC-20 fungible token on the Ethereum Virtual Machine (EVM). When deployed to an EVM network (such as Ethereum Sepolia, Metis Sepolia, or Avalanche Fuji), it stores token metadata (`name`, `symbol`, `decimals`, `totalSupply`), tracks per-address balances in permanent contract storage (`balanceOf`), mints the initial supply to the deployer (`msg.sender`), and allows any holder to transfer tokens while emitting `Transfer` event logs for wallets and block explorers.

#### Line-by-line explanation
- **Line 1 (`// SPDX-License-Identifier: MIT`):** Machine-readable comment specifying the open-source license (`MIT`). The Solidity compiler (`solc`) emits a warning if this header is missing because deployed smart contract source code is typically verified publicly on block explorers.
- **Line 2 (`pragma solidity ^0.8.20;`):** Compiler version directive. The caret (`^`) permits any compiler version from `0.8.20` up to (but excluding) `0.9.0`. Solidity `0.8.x` automatically reverts on integer overflow or underflow without needing external `SafeMath` libraries.
- **Line 4 (`contract BlockyToken {`):** Declares the smart contract container, analogous to a class definition whose single deployed instance lives permanently at an on-chain `0x...` address.
- **Lines 5–8 (`name`, `symbol`, `decimals`, `totalSupply`):**
  - `string public name = "Blocky Token";` — UTF-8 string stored in contract storage slot 0.
  - `string public symbol = "BLOCKY";` — Ticker string stored in contract storage.
  - `uint8 public decimals = 18;` — 8-bit unsigned integer specifying that 1 human-readable token equals \(10^{18}\) base integer units.
  - `uint256 public totalSupply;` — 256-bit unsigned integer holding the total number of base units in existence.
  - Marking a state variable `public` instructs `solc` to automatically generate an external read-only getter function of the same name (e.g., `symbol()`, `decimals()`) in the contract's ABI.
- **Line 10 (`mapping(address => uint256) public balanceOf;`):** Declares an on-chain hash-table mapping 20-byte EVM addresses (`address`) to 256-bit unsigned integer balances (`uint256`). Any uninitialized key defaults to `0`. Because it is `public`, `solc` generates the `balanceOf(address)` view function required by the ERC-20 standard.
- **Line 12 (`event Transfer(address indexed from, address indexed to, uint256 value);`):** Declares an EVM log event emitted when tokens are minted or transferred. The `indexed` keyword places `from` and `to` into searchable bloom-filter log topics so Etherscan and MetaMask can filter transfers by wallet address.
- **Lines 14–18 (`constructor(uint256 initialSupply)`):**
  - Executes **once** during the contract creation transaction.
  - `totalSupply = initialSupply * (10 ** uint256(decimals));` scales the whole-token argument (e.g., `1_000_000`) into 18-decimal base units (\(1{,}000{,}000 \times 10^{18}\)).
  - `balanceOf[msg.sender] = totalSupply;` credits the entire supply to `msg.sender` (the wallet address that signed the deployment transaction).
  - `emit Transfer(address(0), msg.sender, totalSupply);` records the standard ERC-20 mint event from the zero address (`0x0000000000000000000000000000000000000000`).
- **Lines 20–26 (`function transfer(address to, uint256 amount) public returns (bool)`):**
  - `require(balanceOf[msg.sender] >= amount, "Not enough BLOCKY");` validates that the caller has sufficient balance; if false, execution halts, all state changes in the transaction roll back atomically, and the error string is returned.
  - `balanceOf[msg.sender] -= amount;` and `balanceOf[to] += amount;` debit the sender and credit the recipient in storage.
  - `emit Transfer(msg.sender, to, amount);` logs the transfer receipt and `return true;` satisfies the ERC-20 return signature.

#### Underlying concepts
- **Fixed-Point Integer Arithmetic:** The EVM has no floating-point types (`float`/`double`) because IEEE-754 rounding differences across hardware would break consensus. All token amounts are stored as integers scaled by \(10^{\text{decimals}}\).
- **Atomic State Transitions:** If `require(...)` fails or gas runs out mid-execution, the EVM reverts all state modifications made during that call.

---

### Topic / symbol: `compile_contract` and `main` (Python Web3 Deployer)
- **Source path:** `labs/solidity/deploy_token.py`
- **Function/class:** `compile_contract()`, `main()`
- **Git revision or diff baseline:** `3effe17` on `feature/web3-solidity-lab`
- **Code status:** Tested (Compilation + RPC connection + transaction signing verified)

#### Line-by-line explanation
- **Lines 8–10 (`RPC_URL`, `CHAIN_ID`, `SOL_PATH`):** Configures the Ethereum Sepolia JSON-RPC endpoint (`https://ethereum-sepolia-rpc.publicnode.com`), EIP-155 Chain ID (`11155111`), and resolves `BlockyToken.sol` relative to `__file__`.
- **Lines 13–21 (`compile_contract()`):**
  - Ensures `solc` `0.8.20` is installed via `solcx.install_solc("0.8.20")`.
  - Uses `solcx.compile_files([SOL_PATH], output_values=["abi", "bin"], solc_version="0.8.20")` to read `BlockyToken.sol` directly from disk (avoiding the Windows `<stdin>` pipe bug in `compile_source`).
  - Extracts and returns `(abi, bytecode)`.
- **Lines 24–66 (`main()`):**
  - Compiles the contract and connects `Web3(Web3.HTTPProvider(RPC_URL))`.
  - Reads `PRIVATE_KEY` from the environment or prompts securely via `getpass.getpass(...)` (supporting an empty-Enter dry run).
  - Derives the EOA (`account = w3.eth.account.from_key(private_key)`) and queries `w3.eth.get_balance(account.address)`.
  - Builds the deployment transaction via `Token.constructor(1_000_000).build_transaction({"chainId": CHAIN_ID, "from": account.address, "nonce": w3.eth.get_transaction_count(account.address)})`.
  - Signs locally with `account.sign_transaction(tx)`, broadcasts via `w3.eth.send_raw_transaction(signed_tx.raw_transaction)`, and awaits `w3.eth.wait_for_transaction_receipt(tx_hash)`.

---

### Topic / symbol: Multi-Asset CoinGecko ETL (`init_schema.py` & `fetch_prices.py`)
- **Source path:** `data/etl/init_schema.py`, `data/etl/fetch_prices.py`
- **Function/class:** `SEED_SQL`, `fetch_prices(coingecko_id)`, `save_prices(conn, asset_id, payload)`, `main()`
- **Git revision or diff baseline:** Merged into `dev` at `830f1bf`
- **Code status:** Tested & Verified (`ETH: wrote 31 rows`, `BTC: wrote 31 rows`)

#### Summary of verified implementation
- `data/etl/init_schema.py` creates `assets`, `price_daily`, and view `v_price_trends`, seeding `(1, 'ETH', 'Ethereum', 'ethereum')` and `(2, 'BTC', 'Bitcoin', 'bitcoin')` via `INSERT OR IGNORE`.
- `data/etl/fetch_prices.py` formats `API_TEMPLATE` with `{coingecko_id}`, converts millisecond UTC timestamps to `YYYY-MM-DD`, and performs an idempotent `INSERT INTO price_daily ... ON CONFLICT(asset_id, price_date) DO UPDATE` for both ETH (`asset_id=1`) and BTC (`asset_id=2`).
