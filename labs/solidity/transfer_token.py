import getpass
import os

from web3 import Web3

RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
CHAIN_ID = 11155111
TOKEN_ADDRESS = "0x39e1B4440B08122Cc54772c2181899A86b03569f"
RECIPIENT_ADDRESS = "0x1111111111111111111111111111111111111111"
HUMAN_AMOUNT = 250  # 250 BLOCKY tokens

TRANSFER_ABI = [
    {
        "name": "decimals",
        "outputs": [{"type": "uint8"}],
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
    {
        "name": "transfer",
        "inputs": [
            {"name": "to", "type": "address"},
            {"name": "amount", "type": "uint256"},
        ],
        "outputs": [{"type": "bool"}],
        "stateMutability": "nonpayable",
        "type": "function",
    },
]


def main():
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    contract = w3.eth.contract(address=TOKEN_ADDRESS, abi=TRANSFER_ABI)

    private_key = (
        os.getenv("PRIVATE_KEY")
        or getpass.getpass(
            "Paste your MetaMask Sepolia Private Key (hidden input): "
        ).strip()
    )
    if not private_key:
        print("Cancelled — no private key entered.")
        return

    account = w3.eth.account.from_key(private_key)
    decimals = contract.functions.decimals().call()
    raw_amount = HUMAN_AMOUNT * (10**decimals)

    print(f"Sending {HUMAN_AMOUNT} BLOCKY ({raw_amount} raw units)")
    print(f"  From: {account.address}")
    print(f"  To:   {RECIPIENT_ADDRESS}")

    tx = contract.functions.transfer(RECIPIENT_ADDRESS, raw_amount).build_transaction(
        {
            "chainId": CHAIN_ID,
            "from": account.address,
            "nonce": w3.eth.get_transaction_count(account.address),
        }
    )

    signed_tx = account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"Broadcasted! Waiting for Sepolia confirmation... (tx: 0x{tx_hash.hex()})")

    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    sender_bal = contract.functions.balanceOf(account.address).call() / (10**decimals)
    recipient_bal = contract.functions.balanceOf(RECIPIENT_ADDRESS).call() / (
        10**decimals
    )

    print(f"\nConfirmed in Block #{receipt.blockNumber}! (Gas used: {receipt.gasUsed})")
    print(f"  Your new balance:      {sender_bal:,.2f} BLOCKY")
    print(f"  Recipient new balance: {recipient_bal:,.2f} BLOCKY")
    print(f"  Etherscan Tx: https://sepolia.etherscan.io/tx/0x{tx_hash.hex()}")


if __name__ == "__main__":
    main()
