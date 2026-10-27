# Multi-Language Comparisons

> Compare the project's actual code with relevant languages enabled in `WORKFLOW_SETTINGS.yaml`.

---

### Concept: Key-Value Balance Storage & Atomic Transfers
- **Source language and path:** Solidity — `labs/solidity/BlockyToken.sol` (lines 10, 20–26)
- **Revision:** `3effe17` (`feature/web3-solidity-lab`)
- **Chosen enabled comparison languages:** `solidity`, `python`, `sql`, `rust`

**Shared idea:** Storing a numeric balance for each unique account identifier and safely transferring an amount from sender to receiver only when the sender's balance is sufficient.

| Language | Minimal illustrative syntax | Main conceptual difference |
|---|---|---|
| **Solidity** (`BlockyToken.sol`) | `mapping(address => uint256) public balanceOf;`<br>`require(balanceOf[msg.sender] >= amount, "Not enough");`<br>`balanceOf[msg.sender] -= amount;` | Persistent on-chain EVM storage. Missing keys default to `0` (no `KeyError`). If `require` fails, the entire transaction reverts atomically. |
| **Python** | `balance_of: dict[str, int] = defaultdict(int)`<br>`if balance_of[sender] < amount: raise ValueError(...)`<br>`balance_of[sender] -= amount` | Lives in volatile RAM unless explicitly saved to disk/DB. Standard `dict` raises `KeyError` on missing keys unless `.get(k, 0)` or `defaultdict` is used. Exceptions do not automatically roll back prior mutations! |
| **SQL** (SQLite) | `CREATE TABLE balances (address TEXT PRIMARY KEY, balance INTEGER NOT NULL);`<br>`BEGIN; UPDATE balances SET balance = balance - ? WHERE address = ? AND balance >= ?; COMMIT;` | Stored on disk in B-tree pages. Atomicity comes from `BEGIN ... COMMIT / ROLLBACK` transactions rather than EVM execution frames. |
| **Rust** | `let mut balances: HashMap<Address, u128> = HashMap::new();`<br>`let bal = balances.entry(sender).or_insert(0);`<br>`if *bal < amount { return Err("Not enough"); }` | Compile-time ownership and borrow-checking; errors are returned explicitly via `Result<T, E>` rather than throwing exceptions or halting a VM. |

**Semantics to watch:**
1. **Default values vs. Missing keys:** In Solidity `mapping(address => uint256)`, every possible `address` virtually exists with value `0`, and you **cannot iterate** over all keys (`for addr in balanceOf` does not exist in Solidity!). In Python (`dict`) and SQL (`SELECT * FROM balances`), you can iterate over all rows/keys, and missing keys are distinct from `0`.
2. **Integer Overflow & Decimals:**
   - **Python** `int` has arbitrary precision (never overflows).
   - **Solidity** `uint256` is fixed at 256 bits (`0` to \(2^{256}-1\)) and reverts on underflow (e.g., subtracting `1` from `0` automatically reverts in Solidity `^0.8.0`).
   - **SQL (SQLite)** `INTEGER` is up to 64-bit signed (`-9.22e18` to `+9.22e18`), which means a raw 256-bit Ethereum wei balance (`10^24` for 1M tokens) exceeds SQLite's 64-bit integer limit and must be stored as `TEXT` or scaled decimal in SQLite!

**Limitations:** Examples above are pedagogical comparisons showing how each language models account state; Python and SQL do not execute inside the `.sol` file.

---

### Concept: Interface Definitions (ABI) & Read-Only Queries
- **Source language and path:** Python — `labs/solidity/read_token.py` (lines 7–54)
- **Revision:** working tree (`feature/web3-solidity-lab`)
- **Chosen enabled comparison languages:** `python`, `solidity`, `sql`, `typescript` / `react`

**Shared idea:** Declaring a typed schema/interface for remote state and executing a side-effect-free read query against a specific record or contract address.

| Language / Tool | Minimal illustrative syntax | Main conceptual difference |
|---|---|---|
| **Python** (`web3.py` in `read_token.py`) | `contract = w3.eth.contract(address=ADDR, abi=ERC20_ABI)`<br>`raw = contract.functions.balanceOf(WALLET).call()` | `ERC20_ABI` is a runtime Python `list[dict]` inspected dynamically to ABI-encode selector + arguments into an `eth_call` JSON-RPC request and decode `uint256` into a Python `int`. |
| **Solidity** (`BlockyToken.sol`) | `mapping(address => uint256) public balanceOf;`<br>*(or explicit)* `function balanceOf(address a) external view returns (uint256)` | Marking a state variable `public` auto-generates a `view` getter in bytecode. The `view` mutability guarantees the EVM `STATICCALL` opcode cannot modify state. |
| **SQL** (Query language) | `SELECT balance FROM balances WHERE address = :wallet;` | Declarative query over a relational table/view. The DB engine parses the SQL against its internal catalog schema rather than requiring the client to supply an ABI definition. |
| **TypeScript / React** (`viem` / `wagmi`) | `const raw = await publicClient.readContract({`<br>`  address, abi: erc20Abi, functionName: "balanceOf", args: [wallet]`<br>`});` *(or `useReadContract` hook in React)* | With `as const` on the ABI, TypeScript infers exact argument and return types (`bigint`) at **compile time**, whereas Python `web3.py` resolves ABI types at **runtime**. |

**Semantics to watch:**
1. **Client-Supplied Schema (ABI) vs. Server-Side Schema (SQL):** EVM bytecode on-chain stores only raw 4-byte function selectors (e.g., `0x70a08231` for `balanceOf(address)`) and 32-byte words—it does not store function names or types. If your client-side `ERC20_ABI` in Python or TypeScript declares the wrong output type, decoding fails or misinterprets bytes on the client. In SQL, the database server owns and enforces the table/view schema.
2. **Read-Only Enforcement (`view` / `.call()` vs. `SELECT`):**
   - In **Python (`web3.py`)** and **TypeScript (`viem`)**, `.call()` / `readContract` invokes the RPC method `eth_call`, which executes locally on the RPC node's current state snapshot without signing a transaction, spending gas, or broadcasting to consensus.
   - In **Solidity**, `stateMutability: "view"` compiles to expect `STATICCALL`, which reverts at the EVM level if any state write (`SSTORE`) is attempted.
   - In **SQL**, `SELECT` is read-only by statement type and runs inside a read transaction snapshot.
3. **Number Precision Across Boundaries (`uint256` $\rightarrow$ `int` / `bigint` / `float`):**
   - **Python** transparently decodes Solidity `uint256` into an arbitrary-precision `int`, though `raw_balance / (10**decimals)` (line 54) converts it to an IEEE-754 `float` (53 bits of significand precision, ~15–17 decimal digits).
   - **TypeScript (`viem`)** decodes `uint256` into a native JS `bigint` (`1000000000000000000n`) because standard JS `number` (`float64`) cannot safely represent integers above \(2^{53} - 1\).
   - **React** components cannot execute async RPC calls directly during render; in React, `readContract` is wrapped in state/effect hooks (e.g., `useReadContract` from `wagmi`) that manage loading, caching, and re-rendering when data arrives.

**Limitations:** Examples above are pedagogical comparisons; React is a UI library (using hooks around `viem`/`ethers` for state lifecycle) and SQL is a declarative query language rather than a general-purpose programming language.

---

### Concept: Building, Signing, and Broadcasting a State-Changing ERC-20 Transfer
- **Source language and path:** Python — `labs/solidity/transfer_token.py` (lines 28–84)
- **Revision:** working tree (`feature/web3-solidity-lab`)
- **Chosen enabled comparison languages:** `python`, `typescript`, `rust`, `solidity`

**Shared idea:** Constructing an ABI-encoded call to `transfer(address,uint256)`, attaching replay-protection metadata (`chainId`, `nonce`, gas parameters), signing locally with a secp256k1 private key, broadcasting the raw signed payload (`eth_sendRawTransaction`), and awaiting block inclusion (`eth_getTransactionReceipt`).

| Language / Library | Minimal illustrative syntax | Main conceptual difference |
|---|---|---|
| **Python** (`web3.py` in `transfer_token.py`) | `tx = contract.functions.transfer(to, raw_amount).build_transaction({"chainId": CHAIN_ID, "from": acct.address, "nonce": w3.eth.get_transaction_count(acct.address)})`<br>`signed = acct.sign_transaction(tx)`<br>`tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)`<br>`receipt = w3.eth.wait_for_transaction_receipt(tx_hash)` | Synchronous, explicit 4-step pipeline (`build_transaction` $\rightarrow$ `sign_transaction` $\rightarrow$ `send_raw_transaction` $\rightarrow$ `wait_for_transaction_receipt`). ABI and dictionary keys are validated at **runtime**. |
| **TypeScript** (`viem` / `ethers`) | **viem:**<br>`const hash = await walletClient.writeContract({ address, abi: erc20Abi, functionName: "transfer", args: [to, rawAmount] });`<br>`const receipt = await publicClient.waitForTransactionReceipt({ hash });` | Asynchronous (`Promise` / `async`/`await`). `walletClient.writeContract` automatically queries the nonce, estimates gas/fees, signs locally, and sends the raw transaction. With `as const` ABI, `args: [Address, bigint]` is checked at **compile time**. |
| **Rust** (`alloy`) | `sol! { #[sol(rpc)] interface IERC20 { function transfer(address to, uint256 amount) external returns (bool); } }`<br>`let pending = contract.transfer(to, U256::from(raw_amount)).send().await?;`<br>`let receipt = pending.get_receipt().await?;` | Zero-cost compile-time code generation via the `sol!` procedural macro. A `Provider` with `EthereumWallet` filler populates `nonce`, `chain_id`, and EIP-1559 fees, signs, and broadcasts; errors propagate via `Result<T, E>` and `?`. |
| **Solidity** (`BlockyToken.sol` on-chain target) | `function transfer(address to, uint256 amount) public returns (bool)` | Executes **inside** the EVM only after a validator includes the signed transaction in a block. `msg.sender` is cryptographically recovered from the ECDSA signature (`v, r, s`) rather than passed as a function argument. |

---

### Concept: Upserting 256-Bit On-Chain Integer Balances into a Relational Database
- **Source language and path:** Python + SQL (SQLite) — `labs/solidity/read_token.py` (lines 57–126)
- **Revision:** working tree (`feature/web3-solidity-lab`)
- **Chosen enabled comparison languages:** `python`, `sql`, `rust`

**Shared idea:** Persisting on-chain token balances keyed by `(wallet_address, token_address)` idempotently—inserting new token rows or updating existing rows on conflict—without overflowing the database's integer storage type when storing 256-bit `uint256` wei values.

| Stack / Engine | Minimal illustrative syntax | Main conceptual difference |
|---|---|---|
| **Python + SQLite** (`sqlite3` in `read_token.py`) | `raw_balance TEXT NOT NULL, human_balance REAL NOT NULL, PRIMARY KEY (wallet_address, token_address)`<br>`INSERT INTO wallet_balances (...) VALUES (?, ?, ..., ?) ON CONFLICT(wallet_address, token_address) DO UPDATE SET raw_balance = excluded.raw_balance, ...` | SQLite `INTEGER` is capped at signed 64-bit (`i64`, max \(\approx 9.22 \times 10^{18}\)). Converting `raw_balance` via `str(raw_balance)` stores exact base-10 digits in `TEXT`, while `human_balance` (`REAL` / `f64`) provides SQL numeric sorting/filtering. |
| **PostgreSQL** (`NUMERIC(78, 0)`) | `raw_balance NUMERIC(78, 0) NOT NULL, human_balance NUMERIC(78, 18) NOT NULL, PRIMARY KEY (wallet_address, token_address)` | PostgreSQL's arbitrary-precision `NUMERIC(78, 0)` natively holds up to 78 decimal digits (covering \(2^{256}-1 \approx 1.1579 \times 10^{77}\)) and supports exact server-side arithmetic (`SUM`, `>`, `ORDER BY`) without `TEXT` or `float64` precision loss. |
| **Rust + `sqlx`** (SQLite or Postgres) | `sqlx::query!("INSERT INTO wallet_balances ... ON CONFLICT (wallet_address, token_address) DO UPDATE ...", ...).execute(&pool).await?;` | `sqlx::query!` connects to the development database at **compile time** to verify SQL syntax, table/column names, and Rust parameter types before the binary can compile. |

---

### Concept: Cryptographic Primitives & Recursive Merkle Trees (Python vs. Haskell vs. Solidity)
- **Source language and path:** Python — `labs/crypto/01_hashing_and_selectors.py`, `02_keys_and_signatures.py`, `03_merkle_tree.py`
- **Revision:** `feature/crypto-python-haskell` merged into `dev`
- **Chosen enabled comparison languages:** `python`, `haskell`, `solidity`, `rust`

| Concept | Python (`labs/crypto/`) | Haskell (Pure Functional Math) | Solidity (EVM On-Chain) |
|---|---|---|---|
| **Mapping Slot Hash** | `keccak(encode(["address", "uint256"], [addr, 4]))` | `mappingSlot addr s = keccak256 (pad32 addr <> pad32 s)` | `balanceOf[addr]` *(compiler generates `keccak256(abi.encode(addr, 4))` automatically)* |
| **Address Derivation** | `to_checksum_address(keccak(priv.public_key.to_bytes())[-20:])` | `deriveAddress = takeLast20Bytes . keccak256 . derivePublicKey` | `ecrecover(hash, v, r, s)` returns `address` directly in EVM precompile `0x01` |
| **Merkle Tree Definition** | `hash_pair(left: bytes, right: bytes) -> bytes` over lists | `data MerkleTree = Leaf Hash \| Node Hash MerkleTree MerkleTree` | `keccak256(abi.encodePacked(left, right))` inside `verifyProof` |

