<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Digital Proof of Integrity Project

This is a blockchain-based digital proof of integrity system using Ethereum smart contracts and Streamlit.

## Project Structure
- `contracts/` - Solidity smart contracts
- `scripts/` - Deployment and utility scripts
- `test/` - Smart contract tests
- `blockchain_integration.py` - Web3 integration module
- `streamlit_app_blockchain.py` - Main Streamlit application

## Development Guidelines

### Smart Contract Development
- Use Solidity 0.8.19 for contracts
- Follow OpenZeppelin security patterns
- Include comprehensive tests for all functions
- Use events for important state changes

### Python Development
- Use type hints for all function parameters
- Handle blockchain connection errors gracefully
- Implement fallback mechanisms for offline development
- Follow PEP 8 style guidelines

### Testing
- Write comprehensive tests for smart contracts
- Test both successful and error cases
- Include gas optimization tests
- Test integration between Streamlit and blockchain

### Security Considerations
- Never commit private keys or API keys
- Use environment variables for sensitive data
- Validate all inputs before blockchain transactions
- Implement proper error handling for failed transactions
