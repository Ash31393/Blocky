# Technical Walkthrough

> Detailed, line-by-line analysis of *real* project code. No arbitrary length cap.

---

### Topic / symbol: `BlockyToken` (Minimal ERC-20 Smart Contract)
- **Source path:** `labs/solidity/BlockyToken.sol`
- **Function/class:** `contract BlockyToken` (`constructor`, `transfer`)
- **Git revision or diff baseline:** `3effe17` on `feature/web3-solidity-lab`
- **Code status:** Applied, Compiled (`solc 0.8.20`, bytecode length `7984` hex chars), and Deployed on Ethereum Sepolia at `0x39e1B4440B08122Cc54772c2181899A86b03569f`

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

---

### Topic / symbol: `ERC20_ABI` and `main` (On-Chain ERC-20 State Reader)
- **Source path:** `labs/solidity/read_token.py`
- **Function/class:** `ERC20_ABI` (module-level constant), `main()`
- **Git revision or diff baseline:** Working tree on `feature/web3-solidity-lab` relative to `3effe17`
- **Code status:** Applied, Executed & Verified against Ethereum Sepolia (`Token: Blocky Token (BLOCKY) | Decimals: 18`, `Raw uint256 balance on-chain: 1000000000000000000000000`, `Human-readable balance: 1,000,000.00 BLOCKY`)

#### Purpose and context
`read_token.py` connects to the Ethereum Sepolia testnet over JSON-RPC and queries the live deployed `BlockyToken` smart contract (`0x39e1B4440B08122Cc54772c2181899A86b03569f`) without needing the Solidity source file (`BlockyToken.sol`), compiler (`solcx`), or a private key. Because every ERC-20 token exposes the same standard function signatures (`name()`, `symbol()`, `decimals()`, `totalSupply()`, `balanceOf(address)`), providing a minimal JSON **Application Binary Interface (ABI)** alongside the contract's `0x...` address is enough for `web3.py` to encode read-only `eth_call` requests, decode the raw 32-byte hexadecimal return payloads into native Python types (`str` and `int`), and scale the raw `uint256` integer balance into a human-readable decimal amount.

#### Line-by-line explanation
- **Line 1 (`from web3 import Web3`):** Named import bringing the primary `Web3` client class from the `web3` package into module scope.
- **Lines 3–5 (`RPC_URL`, `TOKEN_ADDRESS`, `WALLET_ADDRESS`):**
  - `RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"` (`str`): The HTTPS endpoint of a public Ethereum Sepolia JSON-RPC node.
  - `TOKEN_ADDRESS = "0x39e1B4440B08122Cc54772c2181899A86b03569f"` (`str`): The 20-byte EIP-55 checksummed contract address returned by `receipt.contractAddress` when `BlockyToken` was deployed in `deploy_token.py`.
  - `WALLET_ADDRESS = "0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38"` (`str`): The 20-byte EIP-55 checksummed Externally Owned Account (EOA) address of the deployer wallet whose token balance we want to inspect.
- **Lines 7–43 (`ERC20_ABI = [...]`):**
  - A Python `list[dict[str, Any]]` where each dictionary describes one callable `view` getter synthesized by `solc` for the `public` state variables in `BlockyToken.sol` (`name`, `symbol`, `decimals`, `totalSupply`, and `balanceOf`).
  - `"stateMutability": "view"` declares that the function reads contract storage (`SLOAD`) without modifying any on-chain state (`SSTORE` or `LOG`).
  - For `balanceOf` (lines 36–42), `"inputs": [{"name": "account", "type": "address"}]` specifies that the mapping getter takes an `address` key and returns `"outputs": [{"type": "uint256"}]`.
- **Lines 46–48 (`main()`, `w3`, `contract`):**
  - `w3 = Web3(Web3.HTTPProvider(RPC_URL))` creates the JSON-RPC client lazily.
  - `contract = w3.eth.contract(address=TOKEN_ADDRESS, abi=ERC20_ABI)` binds a `Contract` proxy to the deployed address on Sepolia and populates `contract.functions.<name>` from `ERC20_ABI`.
- **Lines 50–53 (`.functions.<name>().call()`):**
  - `contract.functions.name()` validates arguments (0 args) and prepares the 4-byte function selector (`0x06fdde03`, first 4 bytes of `keccak256("name()")`).
  - Chaining `.call()` executes an `eth_call` JSON-RPC request against the Sepolia node and ABI-decodes the response (`"Blocky Token"`, `"BLOCKY"`, `18`, and `1000000000000000000000000`).
- **Line 54 (`human_balance = raw_balance / (10**decimals)`):**
  - Divides the raw base-unit integer (\(10^{24}\)) by \(10^{18}\) to reverse the constructor scaling and produce `1000000.0`.
- **Lines 56–58 (`print(...)`):**
  - Prints the token metadata, raw `uint256` integer, and formatted human-readable balance (`{human_balance:,.2f}` $\rightarrow$ `1,000,000.00 BLOCKY`).

#### Underlying concepts and tradeoffs
- **4-Byte Selectors & `eth_call`:** EVM bytecode dispatches calls by matching the first 4 bytes of `keccak256("signature")` (e.g., `balanceOf(address)` $\rightarrow$ `0x70a08231`). Because `.call()` executes locally on the RPC node's state snapshot via `eth_call`, it costs zero gas, requires no private key, and returns immediately.
- **Precision Tradeoff (`float` vs `Decimal`):** Python `int` has arbitrary precision, whereas `float` (`raw_balance / (10**decimals)`) has 53 bits of significand (~15–17 decimal digits). For exact sub-wei financial accounting, `Decimal(raw_balance) / (Decimal(10) ** decimals)` preserves all 18 decimal places without binary floating-point rounding. Always scale dynamically by `10**decimals` rather than hardcoding `w3.from_wei(..., "ether")`, because tokens like `USDC`/`USDT` use `6` decimals instead of `18`.

