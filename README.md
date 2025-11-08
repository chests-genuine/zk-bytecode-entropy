# zk-bytecode-entropy

## Overview
**zk-bytecode-entropy** is a CLI tool that measures the **entropy** (randomness level) of deployed smart contract bytecode across one or more addresses.  
This can help detect subtle differences between compiled contracts, identify obfuscated or self-modifying bytecode, and study reproducibility in zk/cryptographic systems like **Aztec** and **Zama**.

## Features
- Computes bytecode size, keccak hash, and Shannon entropy  
- Supports multiple addresses in a single run  
- Works with any EVM-compatible RPC (Ethereum, Arbitrum, Base, Optimism, etc.)  
- JSON output for automated pipelines or data collection  
- Lightweight and safe (read-only RPC usage)  

## Installation
1. Install Python 3.9+  
2. Install dependencies:
   pip install web3 eth-utils
3. Set your RPC endpoint or pass it via CLI:
   export RPC_URL=https://mainnet.infura.io/v3/YOUR_KEY

## Usage
Analyze one or more contracts:
   python app.py --addresses 0xYourContract1 0xYourContract2

Custom RPC and block tag:
   python app.py --rpc https://arb1.arbitrum.io/rpc --addresses 0xYourContract --block finalized

JSON output for data processing:
   python app.py --addresses 0xYourContract1 0xYourContract2 --json

## Example Output
🔧 zk-bytecode-entropy  
🔗 RPC: https://mainnet.infura.io/v3/YOUR_KEY  
🧱 Block: latest  
🎯 Contracts to analyze: 2  
🔍 Analyzing 0x00000000219ab540356cBB839Cbe05303d7705Fa ...  
✅ 0x00000000219ab540356cBB839Cbe05303d7705Fa | size: 1023 bytes | entropy: 7.8541 | hash: 0x5a3a64a28a59f47a...  
🔍 Analyzing 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 ...  
✅ 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 | size: 2458 bytes | entropy: 7.9226 | hash: 0xaaf83b92b1ee8f2a...  
📊 Average entropy across 2 valid contracts: 7.8883  
⏱️ Completed in 0.62s  

## Notes
- Entropy close to 8.0 indicates highly random or dense bytecode.  
- Contracts compiled deterministically (same compiler/version/settings) should have identical entropy and hash values.  
- Useful for detecting obfuscation or unauthorized modifications in zk-rollup verifiers, Aztec bridges, or Zama encryption contracts.  
- Entropy is calculated using Shannon’s formula across all bytecode bytes.  
- Safe to run on any RPC — only reads contract code.  
- Exit code 0 always (informational tool).  
