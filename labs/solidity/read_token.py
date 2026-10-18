from web3 import Web3

RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
TOKEN_ADDRESS = "0x39e1B4440B08122Cc54772c2181899A86b03569f"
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


def main():
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    contract = w3.eth.contract(address=TOKEN_ADDRESS, abi=ERC20_ABI)

    name = contract.functions.name().call()
    symbol = contract.functions.symbol().call()
    decimals = contract.functions.decimals().call()
    raw_balance = contract.functions.balanceOf(WALLET_ADDRESS).call()
    human_balance = raw_balance / (10**decimals)

    print(f"Token: {name} ({symbol}) | Decimals: {decimals}")
    print(f"Raw uint256 balance on-chain: {raw_balance}")
    print(f"Human-readable balance:       {human_balance:,.2f} {symbol}")


if __name__ == "__main__":
    main()
