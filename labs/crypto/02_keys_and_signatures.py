import secrets

from eth_keys import keys
from eth_utils import keccak, to_checksum_address
from web3 import Web3


def main():
    # === 1. How MetaMask births a brand-new 32-byte Private Key ===
    raw_private_bytes = secrets.token_bytes(32)  # 32 random bytes = 256 bits
    priv_key = keys.PrivateKey(raw_private_bytes)

    print("=== 1. Generating a 32-Byte Private Key ===")
    print(f"Private Key (32 bytes / 64 hex chars): {priv_key.to_hex()}\n")

    # === 2. What happens inside `w3.eth.account.from_key()` ===
    # Step A: Elliptic Curve multiplication (secp256k1) -> 64-byte Public Key (X, Y)
    pub_key = priv_key.public_key
    raw_pub_bytes = pub_key.to_bytes()  # 64 bytes (32-byte X + 32-byte Y)

    # Step B: Keccak-256 hash of the 64-byte Public Key -> take the LAST 20 bytes!
    pub_key_hash = keccak(raw_pub_bytes)
    last_20_bytes = pub_key_hash[-20:]
    manual_address = to_checksum_address(last_20_bytes)

    # Compare our manual math against Web3's `from_key()` function!
    w3 = Web3()
    web3_account = w3.eth.account.from_key(raw_private_bytes)

    print("=== 2. Deriving Public Key -> Ethereum Address ===")
    print(f"Public Key (64 bytes / 128 hex chars): {pub_key.to_hex()}")
    print(f"Keccak-256 of Public Key (32 bytes):   0x{pub_key_hash.hex()}")
    print(f"Last 20 bytes (Our Manual Math):       {manual_address}")
    print(f"w3.eth.account.from_key() result:      {web3_account.address}")
    is_match = manual_address == web3_account.address
    print(f"Exact Match?                           {is_match}\n")

    # === 3. Digital Signatures (ECDSA) & Address Recovery (ecrecover) ===
    message_hash = keccak(text="Send 250 BLOCKY from my wallet")
    signature = priv_key.sign_msg_hash(message_hash)

    # Anyone on Ethereum can recover WHO signed using ONLY (hash + signature)!
    recovered_pub_key = signature.recover_public_key_from_msg_hash(message_hash)
    recovered_address = recovered_pub_key.to_checksum_address()

    print("=== 3. Signing & Verifying (Without Seeing the Private Key!) ===")
    print(f"Message Hash (32 bytes): 0x{message_hash.hex()}")
    r_short = hex(signature.r)[:18]
    s_short = hex(signature.s)[:18]
    print(f"Signature (v, r, s):     v={signature.v}, r={r_short}..., s={s_short}...")
    print(f"Recovered Signer Wallet: {recovered_address}")
    print(f"Proven Authentic Signer? {recovered_address == manual_address}")


if __name__ == "__main__":
    main()
