import hashlib

from eth_abi import encode
from eth_utils import keccak
from web3 import Web3

RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
TOKEN_ADDRESS = "0x39e1B4440B08122Cc54772c2181899A86b03569f"
WALLET_ADDRESS = "0x92Baa12D2E1B48A5827EFd2D06c07108a8Cf7D38"
BALANCE_OF_SLOT = 4  # Slot index of `mapping(address => uint256) balanceOf`


def main():
    # 1. Bitcoin (SHA-256) vs. Ethereum (Keccak-256)
    message = b"Blocky"
    sha256_hex = hashlib.sha256(message).hexdigest()
    keccak256_hex = keccak(message).hex()

    print("=== 1. SHA-256 (Bitcoin) vs. Keccak-256 (Ethereum) ===")
    print(f"Input bytes:    {message}")
    print(f"SHA-256:        0x{sha256_hex}")
    print(f"Keccak-256:     0x{keccak256_hex}\n")

    # 2. How the EVM turns function names into 4-byte selectors
    print("=== 2. Computing 4-Byte EVM Function Selectors ===")
    for sig in ["name()", "balanceOf(address)", "transfer(address,uint256)"]:
        full_hash = keccak(text=sig).hex()
        selector = full_hash[:8]  # First 4 bytes = 8 hex characters
        print(f"{sig:28} -> 0x{selector}  (from 0x{full_hash[:16]}...)")

    # 3. Computing your exact `mapping` storage locker number with Keccak-256!
    # Formula: keccak256(abi.encode(wallet_address, mapping_slot_index))
    packed_key_and_slot = encode(
        ["address", "uint256"], [WALLET_ADDRESS, BALANCE_OF_SLOT]
    )
    locker_slot_hash = keccak(packed_key_and_slot)

    print("\n=== 3. Reading Your Raw EVM Storage Locker (No ABI!) ===")
    print(f"Calculated 256-bit Locker Slot: 0x{locker_slot_hash.hex()}")

    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    raw_slot_bytes = w3.eth.get_storage_at(TOKEN_ADDRESS, locker_slot_hash)
    raw_uint256 = int.from_bytes(raw_slot_bytes, byteorder="big")
    human_blocky = raw_uint256 / (10**18)

    print(f"Raw 32 bytes on Sepolia disk:   0x{raw_slot_bytes.hex()}")
    print(f"Decoded uint256 balance:        {raw_uint256}")
    print(f"Human-readable balance:         {human_blocky:,.2f} BLOCKY")


if __name__ == "__main__":
    main()
