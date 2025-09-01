import sys
import hashlib
import json

from time import time
from uuid import uuid4

from flask import Flask, jsonify, request

import requests
from urllib.parse import urlparse

class Blockchain(object):
    difficulty_target= "0000"

    def hash_block(self, block):
        block_encoded= json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_encoded).hexdigest()

    def __init__(self):
        self.nodes = set()
        self.chain=[]
        self.current_transactions=[]
        genesis_hash=self.hash_block("genesis_block")
        self.append_block(
            hash_of_previous_block=genesis_hash,
            nonce=self.proof_of_work(0, genesis_hash, []))
    
    def proof_of_work(self, index, hash_of_previous_block, transactions):
        nonce=0
        while self.valid_proof(index, hash_of_previous_block, transactions, nonce) is False:
            nonce += 1

        return nonce

    def valid_proof(self, index, hash_of_previous_block, transactions,nonce):
        content=f'{index}{hash_of_previous_block}{transactions}{nonce}'.encode()
        content_hash= hashlib.sha256(content).hexdigest()
        return content_hash[:len(self.difficulty_target)]== self.difficulty_target

    def append_block(self, nonce, hash_of_previous_block):
        block = { 'index': len(self.chain),
                'timestamp': time(),
                'transactions': self.current_transactions,
                'nonce': nonce,
                'hash_of_previous_block': hash_of_previous_block
                }

        self.current_transactions = []
        self.chain.append(block)
        return block
        
    def add_transactions(self, sender, recipient, amount):
        # Validate transaction before adding
        is_valid, message = self.validate_transaction(sender, recipient, amount)
        if not is_valid:
            raise ValueError(message)
            
        self.current_transactions.append({
            'amount': amount,
            'recipient': recipient,
            'sender': sender,
        })
        return self.last_block['index'] + 1

    @property
    def last_block(self):
        return self.chain[-1]
    
    def get_block(self, index):
        """Get a block by its index"""
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def add_node(self, address):
        parsed_url = urlparse(address)
        self.nodes.add(parsed_url.netloc)
        print(parsed_url.netloc)

    # determine if a given blockchain is valid
    def valid_chain(self, chain):
        if not chain:
            return False
            
        last_block = chain[0]  # the genesis block
        current_index = 1  # starts with the second block
        
        while current_index < len(chain):
            # get the current block
            block = chain[current_index]
            # check that the hash of the previous block is
            # correct by hashing the previous block and then
            # comparing it with the one recorded in the
            # current block
            if block['hash_of_previous_block'] != self.hash_block(last_block):
                return False
            # check that the nonce is correct by hashing the
            # hash of the previous block together with the
            # nonce and see if it matches the target
            if not self.valid_proof(
                current_index,
                block['hash_of_previous_block'],
                block['transactions'],
                block['nonce']):
                return False
            # move on to the next block on the chain
            last_block = block
            current_index += 1
        # the chain is valid
        return True
    
    def get_block_by_hash(self, block_hash):
        """Get a block by its hash"""
        for block in self.chain:
            if self.hash_block(block) == block_hash:
                return block
        return None
    
    def get_balance(self, address):
        """Calculate the balance for a given address"""
        balance = 0
        for block in self.chain:
            for transaction in block['transactions']:
                if transaction['sender'] == address:
                    balance -= transaction['amount']
                if transaction['recipient'] == address:
                    balance += transaction['amount']
        return balance
    
    def get_chain_stats(self):
        """Get statistics about the blockchain"""
        total_transactions = sum(len(block['transactions']) for block in self.chain)
        total_blocks = len(self.chain)
        
        return {
            'total_blocks': total_blocks,
            'total_transactions': total_transactions,
            'pending_transactions': len(self.current_transactions),
            'difficulty_target': self.difficulty_target
        }
    
    def validate_transaction(self, sender, recipient, amount):
        """Validate if a transaction can be made"""
        if amount <= 0:
            return False, "Amount must be positive"
        
        if sender != "0":  # "0" represents mining reward
            sender_balance = self.get_balance(sender)
            if sender_balance < amount:
                return False, f"Insufficient balance. Available: {sender_balance}, Required: {amount}"
        
        return True, "Transaction is valid"
    
    def is_valid(self):
        """Check if the current blockchain is valid"""
        return self.valid_chain(self.chain)

    def update_blockchain(self):
        # get the nodes around us that has been registered
        neighbours = self.nodes
        new_chain = None
        # for simplicity, look for chains longer than ours
        max_length = len(self.chain)
        # grab and verify the chains from all the nodes in
        # our network
        for node in neighbours:
            # get the blockchain from the other nodes
            response = requests.get(f'http://{node}/blockchain')
            if response.status_code == 200:
                length = response.json()['length']
                chain = response.json()['chain']
            # check if the length is longer and the chain
            # is valid
            if length > max_length and self.valid_chain(chain):
                max_length = length
                new_chain = chain
        # replace our chain if we discovered a new, valid
        # chain longer than ours
        if new_chain:
            self.chain = new_chain
            return True
        return False

app = Flask(__name__)
node_identifier= str(uuid4()).replace('-', '')
blockchain= Blockchain()

@app.route('/blockchain', methods=['GET'])
def full_chain():
    response= { 'chain': blockchain.chain,
                'length': len(blockchain.chain),
                }
    return jsonify(response), 200

@app.route('/mine', methods=['GET'])
def mine_block():
    start_time = time()

    blockchain.add_transactions(sender="0", recipient=node_identifier, amount=1)
    last_block_hash = blockchain.hash_block(blockchain.last_block)
    index = len(blockchain.chain)
    nonce = blockchain.proof_of_work(index, last_block_hash, blockchain.current_transactions)
    block = blockchain.append_block(nonce, last_block_hash)

    mining_duration = round(time() - start_time, 4)

    response = {
        'message': "New Block Mined",
        'index': block['index'],
        'hash_of_previous_block': block['hash_of_previous_block'],
        'nonce': block['nonce'],
        'transactions': block['transactions'],
        'mining_time_seconds': mining_duration
    }

    return jsonify(response), 200


@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    start_time = time()
    values = request.get_json()
    required_fields = ['sender', 'recipient', 'amount']
    if not all(k in values for k in required_fields):
        return ('Missing fields', 400)

    # Validate the transaction
    is_valid, message = blockchain.validate_transaction(
        values['sender'], 
        values['recipient'], 
        values['amount']
    )
    
    if not is_valid:
        return jsonify({'error': message}), 400

    index = blockchain.add_transactions(values['sender'], values['recipient'], values['amount'])
    duration = round(time() - start_time, 4)

    response = {
        'message': f'Transaction will be added to block {index}',
        'transaction_add_time_seconds': duration,
        'validation_message': message
    }
    return (jsonify(response), 201)


@app.route('/nodes/add_nodes', methods=['POST'])
def add_nodes():
    # get the nodes passed in from the client
    values = request.get_json()
    nodes = values.get('nodes')
    if nodes is None:
        return "Error: Missing node(s) info", 400
    for node in nodes:
        blockchain.add_node(node)
    response = {
        'message': 'New nodes added',
        'nodes': list(blockchain.nodes),
    }
    return jsonify(response), 201

@app.route('/nodes/sync', methods=['GET'])
def sync():
    start_time = time()
    updated = blockchain.update_blockchain()
    sync_time = round(time() - start_time, 4)

    if updated:
        response = {
            'message': 'The blockchain has been updated to the latest',
            'blockchain': blockchain.chain,
            'sync_time_seconds': sync_time
        }
    else:
        response = {
            'message': 'Our blockchain is the latest',
            'blockchain': blockchain.chain,
            'sync_time_seconds': sync_time
        }
    return jsonify(response), 200

@app.route('/block/<int:index>', methods=['GET'])
def get_block_by_index(index):
    """Get a specific block by its index"""
    block = blockchain.get_block(index)
    if block is None:
        return jsonify({'error': 'Block not found'}), 404
    
    response = {
        'block': block,
        'block_hash': blockchain.hash_block(block)
    }
    return jsonify(response), 200

@app.route('/block/hash/<string:block_hash>', methods=['GET'])
def get_block_by_hash(block_hash):
    """Get a specific block by its hash"""
    block = blockchain.get_block_by_hash(block_hash)
    if block is None:
        return jsonify({'error': 'Block not found'}), 404
    
    response = {
        'block': block,
        'block_hash': block_hash
    }
    return jsonify(response), 200

@app.route('/balance/<string:address>', methods=['GET'])
def get_balance(address):
    """Get the balance for a specific address"""
    balance = blockchain.get_balance(address)
    response = {
        'address': address,
        'balance': balance
    }
    return jsonify(response), 200

@app.route('/pending-transactions', methods=['GET'])
def get_pending_transactions():
    """Get all pending transactions"""
    response = {
        'pending_transactions': blockchain.current_transactions,
        'count': len(blockchain.current_transactions)
    }
    return jsonify(response), 200

@app.route('/stats', methods=['GET'])
def get_blockchain_stats():
    """Get blockchain statistics"""
    stats = blockchain.get_chain_stats()
    response = {
        'statistics': stats,
        'timestamp': time()
    }
    return jsonify(response), 200

@app.route('/validate', methods=['GET'])
def validate_blockchain():
    """Check if the blockchain is valid"""
    is_valid = blockchain.is_valid()
    response = {
        'is_valid': is_valid,
        'message': 'Blockchain is valid' if is_valid else 'Blockchain is invalid',
        'timestamp': time()
    }
    return jsonify(response), 200


if __name__=='__main__':
    #app.run(host='0.0.0.0', port=int(sys.argv[1]))
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    
    print(f"Starting Blockchain Node on port {port}")
    print(f"Node ID: {node_identifier}")
    print(f"Difficulty Target: {blockchain.difficulty_target}")
    print(f"Genesis Block Hash: {blockchain.hash_block(blockchain.chain[0])}")
    print(f"Available endpoints:")
    print(f"  GET  /blockchain - Get full blockchain")
    print(f"  GET  /mine - Mine a new block")
    print(f"  POST /transactions/new - Create new transaction")
    print(f"  POST /nodes/add_nodes - Add new nodes")
    print(f"  GET  /nodes/sync - Sync with other nodes")
    print(f"  GET  /block/<index> - Get block by index")
    print(f"  GET  /block/hash/<hash> - Get block by hash")
    print(f"  GET  /balance/<address> - Get balance for address")
    print(f"  GET  /pending-transactions - Get pending transactions")
    print(f"  GET  /stats - Get blockchain statistics")
    print(f"  GET  /validate - Validate blockchain")
    print(f"Server starting on http://localhost:{port}")
    
    try:
        app.run(host='0.0.0.0', port=port, debug=False)
    except KeyboardInterrupt:
        print("\nShutting down blockchain node...")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)



