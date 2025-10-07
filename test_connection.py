#!/usr/bin/env python3
"""Test blockchain connection"""

from web3 import Web3

# Your contract details
CONTRACT_ADDRESS = "0x950fb7b4718f24b10263585accb987bbe724e867"

# Multiple RPC endpoints to try
RPC_ENDPOINTS = [
    "https://sepolia.infura.io/v3/9aa3d95b3bc440fa88ea12eaa4456161",
    "https://ethereum-sepolia.blockpi.network/v1/rpc/public", 
    "https://rpc.sepolia.org",
    "https://sepolia.gateway.tenderly.co"
]

CONTRACT_ABI = [
    {
        "inputs": [],
        "name": "getTotalRecords",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def test_connection():
    print("🔍 Testing Sepolia connections...")
    
    for i, rpc in enumerate(RPC_ENDPOINTS, 1):
        try:
            print(f"\n{i}. Testing: {rpc}")
            w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={'timeout': 10}))
            
            if w3.is_connected():
                print(f"   ✅ Connected successfully!")
                print(f"   🔗 Block number: {w3.eth.block_number}")
                
                # Test simple contract call
                try:
                    contract = w3.eth.contract(
                        address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                        abi=CONTRACT_ABI
                    )
                    
                    total_records = contract.functions.getTotalRecords().call()
                    print(f"   📊 Total records in contract: {total_records}")
                    print(f"   🎉 Smart contract accessible!")
                    return True
                    
                except Exception as contract_error:
                    print(f"   ⚠️  Connection OK but contract error: {contract_error}")
                    print(f"   💡 This might be normal - checking if contract exists...")
                    
                    # Check if contract has code
                    code = w3.eth.get_code(Web3.to_checksum_address(CONTRACT_ADDRESS))
                    if code == b'':
                        print(f"   ❌ No contract code at address {CONTRACT_ADDRESS}")
                    else:
                        print(f"   ✅ Contract exists but function call failed")
                    return True
                    
            else:
                print(f"   ❌ Connection failed")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n❌ All connections failed")
    return False

if __name__ == "__main__":
    test_connection()
