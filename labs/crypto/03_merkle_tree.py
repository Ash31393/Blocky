from eth_utils import keccak


def hash_leaf(text: str) -> bytes:
    """Hash a single transaction/claim string into a 32-byte leaf."""
    return keccak(text=text)


def hash_pair(left: bytes, right: bytes) -> bytes:
    """Glue two 32-byte child hashes together (64 bytes) and Keccak-256 hash them."""
    return keccak(left + right)


def main():
    # 4 transactions in our block (Tx0 is your real Sepolia BLOCKY transfer!)
    transactions = [
        "Tx0: 0x92Baa... -> 0x1111... (250 BLOCKY)",
        "Tx1: Alice -> Bob (50 BLOCKY)",
        "Tx2: Charlie -> Dave (100 BLOCKY)",
        "Tx3: Eve -> Frank (10 BLOCKY)",
    ]

    # === 1. Build the 4 Leaves (Bottom Row) ===
    h0, h1, h2, h3 = [hash_leaf(tx) for tx in transactions]

    # === 2. Build the 2 Branches (Middle Row) ===
    h01 = hash_pair(h0, h1)
    h23 = hash_pair(h2, h3)

    # === 3. Build the Merkle Root (Top Championship Hash!) ===
    merkle_root = hash_pair(h01, h23)

    print("=== 1. Building the 4-Leaf Merkle Tree ===")
    print(f"Leaf H0 (Your Tx): 0x{h0.hex()[:16]}...")
    print(f"Leaf H1 (Alice):   0x{h1.hex()[:16]}...")
    print(f"Leaf H2 (Charlie): 0x{h2.hex()[:16]}...")
    print(f"Leaf H3 (Eve):     0x{h3.hex()[:16]}...")
    print(f"Branch H01:        0x{h01.hex()[:16]}...")
    print(f"Branch H23:        0x{h23.hex()[:16]}...")
    print(f"MERKLE ROOT:       0x{merkle_root.hex()}\n")

    # === 4. Verify a Merkle Proof for Tx0 (Only needs H1 and H23!) ===
    # Notice we DO NOT need Tx2 or Tx3 to prove Tx0 is in the block!
    computed_h01 = hash_pair(h0, h1)  # Step A: Hash our Leaf H0 with sibling H1
    computed_root = hash_pair(
        computed_h01, h23
    )  # Step B: Hash H01 with sibling branch H23

    print("=== 2. Verifying Merkle Proof for Tx0 ===")
    print(f"Recomputed Root:   0x{computed_root.hex()}")
    print(f"Valid Proof?       {computed_root == merkle_root}\n")

    # === 5. What if someone tampers with Tx0 (e.g., changes 250 to 999,999 BLOCKY)? ===
    fake_h0 = hash_leaf("Tx0: 0x92Baa... -> 0x1111... (999999 BLOCKY)")
    fake_root = hash_pair(hash_pair(fake_h0, h1), h23)

    print("=== 3. Tamper Detection (Changing 250 -> 999999 BLOCKY) ===")
    print(f"Tampered Root:     0x{fake_root.hex()}")
    print(f"Matches Block Root? {fake_root == merkle_root}")


if __name__ == "__main__":
    main()
