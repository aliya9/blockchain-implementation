# Blockchain Implementation

This is a complete blockchain implementation built with Python and Flask, featuring a proof-of-work consensus mechanism, transaction management, and a RESTful API.

## Features

- **Proof of Work Consensus**: Implements SHA-256 hashing with configurable difficulty target
- **Transaction Management**: Create and validate transactions between addresses
- **Block Mining**: Mine new blocks with proof-of-work validation
- **Node Management**: Add and sync with other blockchain nodes
- **Chain Validation**: Verify blockchain integrity and validity
- **RESTful API**: Complete HTTP API for all blockchain operations
- **Balance Tracking**: Calculate balances for any address
- **Statistics**: Get comprehensive blockchain statistics

## Requirements

- Python 3.6+
- Flask
- requests
- hashlib (built-in)
- json (built-in)
- time (built-in)
- uuid (built-in)

## Installation

1. Clone or download the project files
2. Install required dependencies:
   ```bash
   pip install flask requests
   ```

## Usage

### Starting the Blockchain Node

```bash
python blockchain_assessment.py [port]
```

If no port is specified, the default port 5000 will be used.

### API Endpoints

#### Core Blockchain Operations

- **GET** `/blockchain` - Get the full blockchain
- **GET** `/mine` - Mine a new block
- **POST** `/transactions/new` - Create a new transaction
- **GET** `/validate` - Validate the blockchain integrity

#### Block Operations

- **GET** `/block/<index>` - Get a specific block by index
- **GET** `/block/hash/<hash>` - Get a specific block by hash

#### Transaction Operations

- **GET** `/pending-transactions` - Get all pending transactions
- **GET** `/balance/<address>` - Get balance for a specific address

#### Node Management

- **POST** `/nodes/add_nodes` - Add new nodes to the network
- **GET** `/nodes/sync` - Sync with other nodes

#### Statistics

- **GET** `/stats` - Get blockchain statistics

### Example API Usage

#### Create a Transaction

```bash
curl -X POST -H "Content-Type: application/json" -d '{
    "sender": "Alice",
    "recipient": "Bob", 
    "amount": 50
}' http://localhost:5000/transactions/new
```

#### Mine a Block

```bash
curl http://localhost:5000/mine
```

#### Get Blockchain

```bash
curl http://localhost:5000/blockchain
```

#### Get Balance

```bash
curl http://localhost:5000/balance/Alice
```

### Testing

Run the test script to verify all functionality:

```bash
python test_blockchain.py
```

Make sure the blockchain server is running on port 5000 before running the tests.

## Blockchain Structure

Each block contains:
- **index**: Block number in the chain
- **timestamp**: When the block was created
- **transactions**: List of transactions in the block
- **nonce**: Proof-of-work value
- **hash_of_previous_block**: Hash of the previous block

## Consensus Mechanism

The blockchain uses a proof-of-work consensus where:
- The difficulty target is set to "0000" (4 leading zeros)
- Miners must find a nonce that produces a hash starting with the target
- The hash is calculated from: `index + previous_hash + transactions + nonce`

## Security Features

- **Transaction Validation**: Checks for sufficient balance and valid amounts
- **Chain Validation**: Verifies all block hashes and proof-of-work
- **Immutable Blocks**: Once mined, blocks cannot be modified
- **Hash Chaining**: Each block references the previous block's hash

## Network Features

- **Node Registration**: Add other blockchain nodes to the network
- **Chain Synchronization**: Automatically sync with the longest valid chain
- **Distributed Consensus**: Multiple nodes can participate in the network

## Error Handling

The implementation includes comprehensive error handling for:
- Invalid transactions
- Insufficient balances
- Network errors
- Invalid block data
- Missing required fields

## Performance Features

- **Mining Time Tracking**: Measures how long it takes to mine each block
- **Transaction Timing**: Tracks transaction processing time
- **Efficient Hashing**: Uses optimized SHA-256 hashing
- **Memory Management**: Efficient storage of blocks and transactions

## Extensibility

The code is designed to be easily extensible for:
- Different consensus mechanisms
- Additional transaction types
- Enhanced security features
- Performance optimizations
- Additional API endpoints

## Troubleshooting

### Common Issues

1. **Port already in use**: Use a different port number
2. **Connection refused**: Ensure the server is running
3. **Invalid transaction**: Check sender balance and transaction amount
4. **Mining takes too long**: The difficulty target may be too high

### Debug Mode

To enable debug mode, modify the `app.run()` call in the main section:

```python
app.run(host='0.0.0.0', port=port, debug=True)
```

## License

This implementation is provided for educational and assessment purposes.

## Contributing

Feel free to extend and improve this blockchain implementation with additional features and optimizations.
