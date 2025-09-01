#!/usr/bin/env python3
"""
Test script for the Blockchain implementation
This script demonstrates the basic functionality of the blockchain
"""

import requests
import json
import time

def test_blockchain():
    """Test the blockchain functionality"""
    base_url = "http://localhost:5000"
    
    print("Testing Blockchain Implementation")
    print("=" * 50)
    
    # Test 1: Get initial blockchain
    print("\n1. Getting initial blockchain...")
    try:
        response = requests.get(f"{base_url}/blockchain")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Blockchain retrieved successfully")
            print(f"   ✓ Chain length: {data['length']}")
            print(f"   ✓ Genesis block: {data['chain'][0]['index']}")
        else:
            print(f"   ✗ Failed to get blockchain: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("   ✗ Cannot connect to blockchain server. Make sure it's running on port 5000")
        return
    
    # Test 2: Mine a new block
    print("\n2. Mining a new block...")
    try:
        response = requests.get(f"{base_url}/mine")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Block mined successfully")
            print(f"   ✓ Block index: {data['index']}")
            print(f"   ✓ Mining time: {data['mining_time_seconds']} seconds")
            print(f"   ✓ Nonce: {data['nonce']}")
        else:
            print(f"   ✗ Failed to mine block: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error mining block: {e}")
    
    # Test 3: Create a new transaction
    print("\n3. Creating a new transaction...")
    try:
        transaction_data = {
            "sender": "Alice",
            "recipient": "Bob",
            "amount": 50
        }
        response = requests.post(f"{base_url}/transactions/new", json=transaction_data)
        if response.status_code == 201:
            data = response.json()
            print(f"   ✓ Transaction created successfully")
            print(f"   ✓ Will be added to block: {data['message']}")
        else:
            print(f"   ✗ Failed to create transaction: {response.status_code}")
            print(f"   ✗ Response: {response.text}")
    except Exception as e:
        print(f"   ✗ Error creating transaction: {e}")
    
    # Test 4: Get blockchain statistics
    print("\n4. Getting blockchain statistics...")
    try:
        response = requests.get(f"{base_url}/stats")
        if response.status_code == 200:
            data = response.json()
            stats = data['statistics']
            print(f"   ✓ Statistics retrieved successfully")
            print(f"   ✓ Total blocks: {stats['total_blocks']}")
            print(f"   ✓ Total transactions: {stats['total_transactions']}")
            print(f"   ✓ Pending transactions: {stats['pending_transactions']}")
            print(f"   ✓ Difficulty target: {stats['difficulty_target']}")
        else:
            print(f"   ✗ Failed to get statistics: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error getting statistics: {e}")
    
    # Test 5: Validate blockchain
    print("\n5. Validating blockchain...")
    try:
        response = requests.get(f"{base_url}/validate")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Validation completed")
            print(f"   ✓ Blockchain is valid: {data['is_valid']}")
            print(f"   ✓ Message: {data['message']}")
        else:
            print(f"   ✗ Failed to validate blockchain: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error validating blockchain: {e}")
    
    # Test 6: Get updated blockchain
    print("\n6. Getting updated blockchain...")
    try:
        response = requests.get(f"{base_url}/blockchain")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Updated blockchain retrieved")
            print(f"   ✓ New chain length: {data['length']}")
            print(f"   ✓ Latest block index: {data['chain'][-1]['index']}")
        else:
            print(f"   ✗ Failed to get updated blockchain: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Error getting updated blockchain: {e}")
    
    print("\n" + "=" * 50)
    print("Testing completed!")

if __name__ == "__main__":
    test_blockchain()
