# 🔐 Digital Proof of Integrity

> **Blockchain-based file integrity verification system using Ethereum smart contracts and Streamlit**

[![Built with Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-FF6B6B?style=flat-square&logo=streamlit)](https://streamlit.io/)
[![Ethereum](https://img.shields.io/badge/Blockchain-Ethereum-627EEA?style=flat-square&logo=ethereum)](https://ethereum.org/)
[![Solidity](https://img.shields.io/badge/Smart%20Contracts-Solidity-363636?style=flat-square&logo=solidity)](https://soliditylang.org/)
[![Web3.py](https://img.shields.io/badge/Integration-Web3.py-F16822?style=flat-square)](https://web3py.readthedocs.io/)

## 🌟 Overview

The **Digital Proof of Integrity** system provides tamper-proof file verification using blockchain technology. Users can anchor file hashes to the Ethereum Sepolia testnet and later verify file authenticity, ensuring data integrity and creating an immutable audit trail.

### ✨ Key Features

- **🦊 MetaMask Integration**: Seamless blockchain transactions with popup support
- **📁 File Version Tracking**: Automatic detection and management of file versions
- **🔍 Advanced Verification**: Multiple verification methods (Report ID, file re-upload, console scripts)
- **💾 Session Persistence**: Browser localStorage integration for cross-session data
- **⚡ Dual Anchoring Methods**: MetaMask popup and console script alternatives
- **📊 Real-time Statistics**: Live blockchain connection and transaction monitoring
- **🔄 Session Recovery**: Restore previous session data from browser storage

## � Quick Start

### Prerequisites

- **Python 3.8+**
- **Node.js 16+** (for smart contract development)
- **MetaMask** browser extension
- **Sepolia ETH** for transactions ([Get from faucet](https://faucet.sepolia.org/))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/digital-proof-of-integrity.git
   cd digital-proof-of-integrity
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Node.js dependencies**
   ```bash
   npm install
   ```

4. **Start the application**
   ```bash
   # Option 1: Use the startup script
   ./start_app.sh
   
   # Option 2: Manual start
   streamlit run streamlit_app_popup_metamask.py --server.port 8507
   ```

5. **Open in browser**
   - Navigate to: http://localhost:8507
   - Ensure MetaMask is connected to Sepolia testnet

## 📋 Usage Guide

### 1. **File Anchoring** 📤

1. **Upload File**: Drag & drop or select your file
2. **Review Details**: Check file hash and generated Report ID
3. **Execute Transaction**: Click "Execute MetaMask Transaction"
4. **Confirm in MetaMask**: Approve the blockchain transaction
5. **Success**: File hash is permanently recorded on blockchain

### 2. **File Verification** ✅

#### Method A: Report ID Verification
```bash
# Use the generated Report ID (e.g., POI-BUDGET-20251008-v1-A1B2C3)
1. Enter Report ID in verification section
2. Click "Check Report ID"
3. System queries blockchain for verification
```

#### Method B: File Re-upload
```bash
# Re-upload the same file for automatic verification
1. Upload file in verification section
2. System automatically detects if previously anchored
3. Displays verification status
```

#### Method C: Console Scripts
```javascript
// Generated JavaScript console scripts for manual verification
1. Generate verification script in UI
2. Copy script to browser console
3. Execute for blockchain verification
```

### 3. **Session Recovery** 🔄

```bash
# Restore previous session data
1. Click "Session Recovery Available" at top
2. Run recovery script to load previous files
3. All Report IDs and verification data restored
```

## 🔧 Technical Details

### Smart Contract

**Contract Address (Sepolia)**: `0x950fb7b4718f24b10263585accb987bbe724e867`

**Key Functions**:
```solidity
function anchorRecord(
    string memory reportId,
    string memory fileHashSha256,
    string memory mimeType,
    string memory submittedBy
) external

function verifyIntegrity(
    string memory reportId,
    string memory fileHashSha256
) external view returns (bool)

function getTotalRecords() external view returns (uint256)
```

### RPC Endpoints

The system uses multiple RPC endpoints for reliability:
- `sepolia.gateway.tenderly.co`
- `sepolia.rpc.thirdweb.com`
- `eth-sepolia.public.blastapi.io`
- `sepolia.drpc.org`

# Deploy to local network
npm run deploy
```

For Sepolia testnet:
```bash
# Deploy to Sepolia
npm run deploy
```

### 4. Run the Application

```bash
# Start Streamlit app
streamlit run streamlit_app_blockchain.py
```

## 📁 Project Structure

```
├── contracts/
│   └── ProofOfIntegrity.sol       # Main smart contract
├── scripts/
│   └── deploy.js                  # Deployment script
├── test/
│   └── ProofOfIntegrity.test.js   # Contract tests
├── deployments/                   # Contract addresses and ABIs
├── blockchain_integration.py      # Web3 integration module
├── streamlit_app_blockchain.py    # Main Streamlit app
├── hardhat.config.js             # Hardhat configuration
├── package.json                  # Node.js dependencies
└── requirements.txt              # Python dependencies
```

## 🔧 Smart Contract Functions

### Core Functions

- `anchorRecord()` - Anchor a new file hash record
- `getRecord()` - Retrieve a record by report ID
- `verifyIntegrity()` - Verify file hash against stored record
- `recordExists()` - Check if a record exists

### Events

- `RecordAnchored` - Emitted when new record is created
- `RecordUpdated` - Emitted when existing record is updated

## 🌐 Web Interface

The Streamlit interface provides:

1. **Anchor Reports**: Upload files and anchor their hashes to blockchain
2. **Verify Reports**: Upload files and verify against blockchain records
3. **Network Selection**: Choose between localhost and Sepolia
4. **Chain Statistics**: View total records and report IDs

## 🧪 Testing

Run smart contract tests:
```bash
npm test
```

## 🔐 Security Features

- **Input Validation**: All inputs are validated before blockchain transactions
- **Hash Verification**: SHA256 hashes ensure file integrity
- **Access Control**: Only authorized accounts can anchor records
- **Event Logging**: All operations are logged via blockchain events

## 📊 Gas Optimization

The smart contract is optimized for gas efficiency:
- Efficient data structures
- Minimal storage operations
- Optimized function logic

## 🌍 Network Configuration

### Sepolia Testnet
- **Chain ID**: 11155111
- **RPC URL**: Your Infura/Alchemy endpoint
- **Explorer**: https://sepolia.etherscan.io/

### Local Development
- **Chain ID**: 31337
- **RPC URL**: http://127.0.0.1:8545
- **Accounts**: Provided by Hardhat

## 🛠️ Development Commands

```bash
# Compile contracts
npm run compile

# Run tests
npm run test

# Deploy to Sepolia
npm run deploy

# Start local node
npm run node

# Start Streamlit app
npm run dev
```

## 📝 Usage Example

1. **Upload a Revenue Report**: Select your PDF/JSON revenue file
2. **Anchor to Blockchain**: Click "Anchor Now" to store the file hash
3. **Verify Later**: Upload the same file and verify it matches the blockchain record
4. **Check Integrity**: Any tampering will result in hash mismatch

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Review test files for usage examples
3. Create an issue on GitHub

## 🔮 Future Enhancements

- IPFS integration for large file storage
- Digital signature verification
- Role-based access control
- Batch operations for multiple files
- Integration with enterprise systems
