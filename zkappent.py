# app.py
import os
import sys
import json
import time
import argparse
from typing import Dict, Any
from web3 import Web3
from eth_utils import keccak

DEFAULT_RPC = os.environ.get("RPC_URL", "https://mainnet.infura.io/v3/YOUR_INFURA_KEY")

def get_bytecode_hash(w3: Web3, address: str, block: str = "latest") -> str:
    """
    Fetch the bytecode of a contract and return its keccak hash.
    """
    try:
        address = Web3.to_checksum_address(address)
        code = w3.eth.get_code(address, block_identifier=block)
        if len(code) == 0:
            return "0x0"
        return Web3.keccak(code).hex()
    except Exception as e:
        raise RuntimeError(f"Error fetching code for {address}: {e}")

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="zk-bytecode-entropy — analyze and measure smart contract bytecode entropy across deployments (useful for Aztec/Zama research and Web3 reproducibility studies)."
    )
    p.add_argument("--rpc", default=DEFAULT_RPC, help="EVM RPC URL (default from RPC_URL)")
    p.add_argument("--addresses", required=True, nargs="+", help="List of contract addresses to analyze")
    p.add_argument("--block", default="latest", help="Block tag or number (default: latest)")
    p.add_argument("--timeout", type=int, default=30, help="RPC timeout (seconds)")
    p.add_argument("--json", action="store_true", help="Output results as JSON")
    return p.parse_args()

def entropy(bytecode: bytes) -> float:
    """
    Compute Shannon entropy of the bytecode.
    """
    if not bytecode:
        return 0.0
    from math import log2
    freq = {}
    for b in bytecode:
        freq[b] = freq.get(b, 0) + 1
    length = len(bytecode)
    probs = [count / length for count in freq.values()]
    return -sum(p * log2(p) for p in probs)

def analyze_contract(w3: Web3, address: str, block: str) -> Dict[str, Any]:
    """
    Retrieve contract bytecode and compute hash, size, and entropy.
    """
    try:
        address = Web3.to_checksum_address(address)
        code = w3.eth.get_code(address, block_identifier=block)
        code_hash = Web3.keccak(code).hex() if code else None
        size = len(code)
        ent = entropy(code)
        return {
            "address": address,
            "size_bytes": size,
            "bytecode_hash": code_hash,
            "entropy": round(ent, 4)
        }
    except Exception as e:
        return {"address": address, "error": str(e)}

def main() -> None:
    start_time = time.time()
    args = parse_args()
  # ✅ New: Simple RPC format validation
    if not args.rpc.startswith("http"):
        print("❌ Invalid RPC URL format. It must start with 'http' or 'https'.")
        sys.exit(1)
        
    w3 = Web3(Web3.HTTPProvider(args.rpc, request_kwargs={"timeout": args.timeout}))
    if not w3.is_connected():
        print("❌ RPC connection failed. Check your --rpc or RPC_URL.")
        sys.exit(1)

    print("🔧 zk-bytecode-entropy")
    print(f"🔗 RPC: {args.rpc}")
    print(f"🧱 Block: {args.block}")
    print(f"🎯 Contracts to analyze: {len(args.addresses)}")

    results = []
    total_entropy = 0.0
    count_valid = 0

    for addr in args.addresses:
        print(f"🔍 Analyzing {addr} ...")
        result = analyze_contract(w3, addr, args.block)
        results.append(result)
        if "entropy" in result:
            total_entropy += result["entropy"]
            count_valid += 1
        if result.get("error"):
            print(f"❌ {addr}: {result['error']}")
        else:
            print(f"✅ {addr} | size: {result['size_bytes']} bytes | entropy: {result['entropy']} | hash: {result['bytecode_hash'][:18]}...")

    avg_entropy = round(total_entropy / count_valid, 4) if count_valid else 0.0
    print(f"📊 Average entropy across {count_valid} valid contracts: {avg_entropy}")
    print(f"⏱️ Completed in {time.time() - start_time:.2f}s")

    if args.json:
        output = {
            "rpc": args.rpc,
            "block": args.block,
            "contracts": results,
            "average_entropy": avg_entropy,
            "elapsed_seconds": round(time.time() - start_time, 2)
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))

    sys.exit(0)

if __name__ == "__main__":
    main()
