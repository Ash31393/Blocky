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

