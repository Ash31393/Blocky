# Code Walkthrough Index

This is an index of project-specific explanations, not a substitute for them. Technical depth belongs in `TECHNICAL_WALKTHROUGH.md`; intuitive learning belongs in `BEGINNER_EXPLANATIONS.md`; cross-language lessons in `MULTI_LANGUAGE_COMPARISONS.md`.

| Topic / symbol | Source path | Covered revision | Technical | Analogy | Cross-language | Verification |
|---|---|---|---|---|---|---|
| Schema & Multi-Asset Seed (`SEED_SQL`) | `data/etl/init_schema.py` | `830f1bf` (`dev`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`assets` has ETH=1, BTC=2) |
| CoinGecko ETL (`fetch_prices`, `save_prices`, `main`) | `data/etl/fetch_prices.py` | `830f1bf` (`dev`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`ETH: wrote 31 rows`, `BTC: wrote 31 rows`) |
| SQL Analytics Labs 01–05 | `labs/sql/01_fundamentals.sql` .. `05_query_performance.sql` | `5d0c134` (`feature/labs-sql-01`) | `TECHNICAL_WALKTHROUGH.md` | — | `MULTI_LANGUAGE_COMPARISONS.md` | Exercises 1–4 verified in DBeaver 26.2.2 |
| ERC-20 Smart Contract (`BlockyToken`) | `labs/solidity/BlockyToken.sol` | `3effe17` (`feature/web3-solidity-lab`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Deployed on Sepolia (`0x39e1B4440B08122Cc54772c2181899A86b03569f`) |
| Python Web3 Compiler & Deployer (`compile_contract`, `main`) | `labs/solidity/deploy_token.py` | `3effe17` (`feature/web3-solidity-lab`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | — | Tested & Verified (tx `0x52e02585...83f770a1`) |
| Python ERC-20 Reader & SQLite ETL (`ERC20_ABI`, `init_wallet_table`, `main`) | `labs/solidity/read_token.py` | `176745f` (`dev`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`999,750.00 BLOCKY`, `25.00 LINK` saved to SQLite) |
| Python ERC-20 Transfer (`TRANSFER_ABI`, `main`) | `labs/solidity/transfer_token.py` | `176745f` (`dev`) | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (Block `#11959825`, tx `0xf0ea15d9...88b9fad`) |
| Applied Crypto 01: Hashing, ABI Selectors & EVM Storage Slots (`main`) | `labs/crypto/01_hashing_and_selectors.py` | `feature/crypto-python-haskell` | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`999,750.00 BLOCKY` read via `eth_getStorageAt` at slot `0x46986073...`) |
| Applied Crypto 02: Private Keys, `secp256k1` & ECDSA Recovery (`main`) | `labs/crypto/02_keys_and_signatures.py` | `feature/crypto-python-haskell` | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`Exact Match? True`, `Proven Authentic Signer? True`) |
| Applied Crypto 03: Keccak-256 Merkle Trees & Proofs (`hash_leaf`, `hash_pair`, `main`) | `labs/crypto/03_merkle_tree.py` | `feature/crypto-python-haskell` | `TECHNICAL_WALKTHROUGH.md` | `BEGINNER_EXPLANATIONS.md` | `MULTI_LANGUAGE_COMPARISONS.md` | Tested & Verified (`Valid Proof? True`, `Matches Block Root? False` on tamper) |

## Rules
- Record real file/function references and Git revision or diff baseline.
- Explain modified code once; edit outdated entries rather than append duplicates.
- Distinguish features that have only been proposed from code that exists.
- Line numbers are helpful but should be refreshed when the file changes.
