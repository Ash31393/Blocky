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
