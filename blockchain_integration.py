"""
Web3 integration module for connecting Streamlit app with the ProofOfIntegrity smart contract
"""

import json
import os
from web3 import Web3
from pathlib import Path

class BlockchainIntegrity:
    def __init__(self, network="sepolia"):
        """
        Initialize blockchain connection
        
        Args:
            network: "sepolia" for testnet or "localhost" for local development
        """
        self.network = network
        self.web3 = None
        self.contract = None
        self.account = None
        
        # Load configuration
        self._load_config()
        self._connect()
        
    def _load_config(self):
        """Load contract address and ABI from deployment files"""
        project_root = Path(__file__).parent
        
        # Load contract ABI
        abi_path = project_root / "deployments" / "ProofOfIntegrity.json"
        if abi_path.exists():
            with open(abi_path, 'r') as f:
                self.contract_abi = json.load(f)
        else:
            raise FileNotFoundError("Contract ABI not found. Please deploy the contract first.")
        
        # Load contract address
        deployment_path = project_root / "deployments" / f"{self.network}.json"
        if deployment_path.exists():
            with open(deployment_path, 'r') as f:
                deployment_info = json.load(f)
                self.contract_address = deployment_info["address"]
        else:
            raise FileNotFoundError(f"Deployment info for {self.network} not found.")
    
    def _connect(self):
        """Connect to blockchain network"""
        if self.network == "localhost":
            self.web3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
        elif self.network == "sepolia":
            # You'll need to set up your Infura or Alchemy endpoint
            infura_url = os.getenv("SEPOLIA_URL", "https://sepolia.infura.io/v3/YOUR_PROJECT_ID")
            self.web3 = Web3(Web3.HTTPProvider(infura_url))
        
        if not self.web3.is_connected():
            raise ConnectionError(f"Could not connect to {self.network} network")
        
        # Initialize contract
        self.contract = self.web3.eth.contract(
            address=Web3.to_checksum_address(self.contract_address),
            abi=self.contract_abi
        )
        
        # Set up account for transactions (if private key is available)
        private_key = os.getenv("PRIVATE_KEY")
        if private_key:
            self.account = self.web3.eth.account.from_key(private_key)
    
    def anchor_record(self, report_id: str, file_hash: str, mime_type: str, submitter: str):
        """
        Anchor a record on the blockchain
        
        Args:
            report_id: Unique identifier for the report
            file_hash: SHA256 hash of the file (64 characters)
            mime_type: MIME type of the file
            submitter: Identity of the submitter
            
        Returns:
            Transaction hash if successful, None if failed
        """
        if not self.account:
            raise ValueError("No account configured for transactions")
        
        try:
            # Build transaction
            transaction = self.contract.functions.anchorRecord(
                report_id, file_hash, mime_type, submitter
            ).build_transaction({
                'from': self.account.address,
                'gas': 200000,
                'gasPrice': self.web3.to_wei('20', 'gwei'),
                'nonce': self.web3.eth.get_transaction_count(self.account.address),
            })
            
            # Sign and send transaction
            signed_txn = self.web3.eth.account.sign_transaction(transaction, self.account.key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Wait for transaction receipt
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
            
            return {
                "success": True,
                "tx_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_record(self, report_id: str):
        """
        Retrieve a record from the blockchain
        
        Args:
            report_id: The report ID to look up
            
        Returns:
            Record data if found, None if not found
        """
        try:
            record = self.contract.functions.getRecord(report_id).call()
            return {
                "report_id": record[0],
                "file_hash_sha256": record[1],
                "mime_type": record[2],
                "submitted_by": record[3],
                "timestamp": record[4],
                "exists": record[5]
            }
        except Exception as e:
            print(f"Error retrieving record: {e}")
            return None
    
    def record_exists(self, report_id: str) -> bool:
        """Check if a record exists"""
        try:
            return self.contract.functions.recordExists(report_id).call()
        except:
            return False
    
    def verify_integrity(self, report_id: str, file_hash: str) -> bool:
        """
        Verify file integrity against blockchain record
        
        Args:
            report_id: The report ID to verify against
            file_hash: Current file hash to verify
            
        Returns:
            True if hashes match, False otherwise
        """
        try:
            return self.contract.functions.verifyIntegrity(report_id, file_hash).call()
        except:
            return False
    
    def get_total_records(self) -> int:
        """Get total number of records"""
        try:
            return self.contract.functions.getTotalRecords().call()
        except:
            return 0
    
    def get_all_report_ids(self):
        """Get all report IDs (use carefully for large datasets)"""
        try:
            return self.contract.functions.getAllReportIds().call()
        except:
            return []


# Mock implementation for testing without blockchain connection
class MockBlockchainIntegrity:
    def __init__(self):
        self.records = {}
        
    def anchor_record(self, report_id: str, file_hash: str, mime_type: str, submitter: str):
        self.records[report_id] = {
            "report_id": report_id,
            "file_hash_sha256": file_hash,
            "mime_type": mime_type,
            "submitted_by": submitter,
            "timestamp": int(time.time()),
            "exists": True
        }
        return {"success": True, "tx_hash": "0x" + "0" * 64}
    
    def get_record(self, report_id: str):
        return self.records.get(report_id)
    
    def record_exists(self, report_id: str) -> bool:
        return report_id in self.records
    
    def verify_integrity(self, report_id: str, file_hash: str) -> bool:
        record = self.records.get(report_id)
        if record:
            return record["file_hash_sha256"] == file_hash
        return False
