import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from web3 import Web3

DB_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "sqlite" / "blocky_analytics.db"
)
RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
TOKENS = {
    "BlockyToken": "0x39e1B4440B08122Cc54772c2181899A86b03569f",
    "Chainlink LINK": "0x779877A7B0D9E8603169DdbD7836e478b4624789",
}
WALLET_ADDRESS = "0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38"

ERC20_ABI = [
    {
        "name": "name",
        "outputs": [{"type": "string"}],
        "stateMutability": "view",
        "type": "function",
        "inputs": [],
    },
    {
        "name": "symbol",
        "outputs": [{"type": "string"}],
        "stateMutability": "view",
        "type": "function",
        "inputs": [],
    },
    {
        "name": "decimals",
        "outputs": [{"type": "uint8"}],
        "stateMutability": "view",
        "type": "function",
        "inputs": [],
    },
    {
        "name": "totalSupply",
        "outputs": [{"type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
        "inputs": [],
    },
    {
        "name": "balanceOf",
        "inputs": [{"name": "account", "type": "address"}],
        "outputs": [{"type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    },
]


def init_wallet_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS wallet_balances (
            wallet_address TEXT NOT NULL,
            token_address  TEXT NOT NULL,
            symbol         TEXT NOT NULL,
            name           TEXT NOT NULL,
            decimals       INTEGER NOT NULL,
            raw_balance    TEXT NOT NULL,
            human_balance  REAL NOT NULL,
            fetched_at     TEXT NOT NULL,
            PRIMARY KEY (wallet_address, token_address)
        );
        """
    )


def main():
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    eth_balance = w3.from_wei(w3.eth.get_balance(WALLET_ADDRESS), "ether")
    print(f"Wallet: {WALLET_ADDRESS}")
    print(f"Native Gas Balance: {eth_balance:.4f} SepoliaETH\n")

    conn = sqlite3.connect(DB_PATH)
    try:
        init_wallet_table(conn)
        now_utc = datetime.now(UTC).isoformat()

        for label, token_address in TOKENS.items():
            contract = w3.eth.contract(address=token_address, abi=ERC20_ABI)
            name = contract.functions.name().call()
            symbol = contract.functions.symbol().call()
            decimals = contract.functions.decimals().call()
            raw_balance = contract.functions.balanceOf(WALLET_ADDRESS).call()
            human_balance = raw_balance / (10**decimals)

            conn.execute(
                """
                INSERT INTO wallet_balances (
                    wallet_address, token_address, symbol, name,
                    decimals, raw_balance, human_balance, fetched_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(wallet_address, token_address) DO UPDATE SET
                    raw_balance   = excluded.raw_balance,
                    human_balance = excluded.human_balance,
                    fetched_at    = excluded.fetched_at;
                """,
                (
                    WALLET_ADDRESS,
                    token_address,
                    symbol,
                    name,
                    decimals,
                    str(raw_balance),
                    human_balance,
                    now_utc,
                ),
            )

            print(f"[{label}] {name} ({symbol}) | Decimals: {decimals}")
            print(f"  Raw uint256:    {raw_balance}")
            print(f"  Human balance:  {human_balance:,.2f} {symbol}\n")

        conn.commit()
        rows = conn.execute(
            "SELECT symbol, human_balance, token_address FROM wallet_balances"
        ).fetchall()
        print(f"Saved {len(rows)} on-chain balances to SQLite: {rows}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
