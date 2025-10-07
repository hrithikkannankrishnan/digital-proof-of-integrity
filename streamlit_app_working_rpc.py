import streamlit as st
import hashlib
import json
import pyperclip
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Digital Proof of Integrity - Working RPC", 
    page_icon="🔐", 
    layout="wide"
)

# Contract configuration  
CONTRACT_ADDRESS = "0x950fb7b4718f24b10263585accb987bbe724e867"
# Checksum version for Web3.py
CONTRACT_ADDRESS_CHECKSUM = "0x950fb7b4718f24b10263585accb987bbe724e867"

# Try to convert to checksum address
try:
    from web3 import Web3
    CONTRACT_ADDRESS_CHECKSUM = Web3.to_checksum_address(CONTRACT_ADDRESS.lower())
except:
    CONTRACT_ADDRESS_CHECKSUM = CONTRACT_ADDRESS

# TESTED AND WORKING RPC endpoints for Sepolia
RPC_ENDPOINTS = [
    "https://sepolia.gateway.tenderly.co",
    "https://sepolia.rpc.thirdweb.com", 
    "https://eth-sepolia.public.blastapi.io",
    "https://sepolia.drpc.org"
]

def test_blockchain_connection():
    """Test connection to Sepolia with working RPC endpoints"""
    from web3 import Web3
    
    for i, rpc_url in enumerate(RPC_ENDPOINTS):
        try:
            w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': 10}))
            if w3.is_connected():
                # Test with a simple call
                latest_block = w3.eth.block_number
                chain_id = w3.eth.chain_id
                if latest_block > 0 and chain_id == 11155111:  # Sepolia chain ID
                    return True, rpc_url, latest_block, None, w3
        except Exception as e:
            continue
    
    return False, None, None, "All RPC endpoints failed", None

def get_contract_stats(w3):
    """Get contract statistics using established connection with checksum address"""
    try:
        contract_abi = [
            {
                "inputs": [],
                "name": "getTotalRecords",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        contract = w3.eth.contract(
            address=CONTRACT_ADDRESS_CHECKSUM,
            abi=contract_abi
        )
        
        total_records = contract.functions.getTotalRecords().call()
        return total_records, None
        
    except Exception as e:
        error_msg = str(e)
        if "checksum" in error_msg.lower():
            return None, f"Checksum address error: {error_msg[:100]}"
        return None, f"Contract error: {error_msg[:100]}"

def calculate_sha256(data):
    """Calculate SHA256 hash of data"""
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def generate_console_script(file_hash, filename, mime_type):
    """Generate JavaScript console script for blockchain anchoring"""
    timestamp = datetime.now().isoformat()
    
    # Use the first working RPC endpoint
    primary_rpc = RPC_ENDPOINTS[0]
    
    script = f"""
// 🔐 Digital Proof of Integrity - Console Script
// Generated: {timestamp}
// File: {filename}
// Hash: {file_hash}

console.log("🚀 Starting blockchain anchoring for: {filename}");

// Load Web3 if not available
if (typeof Web3 === 'undefined') {{
    console.log("📦 Loading Web3 library...");
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{
        console.log("✅ Web3 loaded successfully");
        executeAnchoring();
    }};
    script.onerror = function() {{
        console.error("❌ Failed to load Web3");
    }};
    document.head.appendChild(script);
}} else {{
    console.log("✅ Web3 already available");
    executeAnchoring();
}}

async function executeAnchoring() {{
    try {{
        // Connect to Sepolia using working RPC
        console.log("🌐 Connecting to Sepolia network...");
        const web3 = new Web3('{primary_rpc}');
        
        // Check connection
        const blockNumber = await web3.eth.getBlockNumber();
        const chainId = await web3.eth.getChainId();
        console.log("✅ Connected! Latest block:", blockNumber);
        console.log("✅ Chain ID:", chainId, "(Sepolia)");
        
        // Connect to MetaMask
        console.log("🦊 Requesting MetaMask connection...");
        if (typeof window.ethereum !== 'undefined') {{
            const accounts = await window.ethereum.request({{ method: 'eth_requestAccounts' }});
            console.log("✅ MetaMask connected:", accounts[0]);
            
            // Switch to Sepolia if needed
            try {{
                await window.ethereum.request({{
                    method: 'wallet_switchEthereumChain',
                    params: [{{ chainId: '0xaa36a7' }}], // Sepolia chain ID
                }});
                console.log("✅ Switched to Sepolia network");
            }} catch (switchError) {{
                console.log("ℹ️ Already on Sepolia or switch failed:", switchError.message);
            }}
            
            // Contract setup
            const contractAddress = '{CONTRACT_ADDRESS}';
            const contractABI = [
                {{
                    "inputs": [
                        {{"internalType": "string", "name": "reportId", "type": "string"}},
                        {{"internalType": "string", "name": "fileHashSha256", "type": "string"}},
                        {{"internalType": "string", "name": "mimeType", "type": "string"}},
                        {{"internalType": "string", "name": "submittedBy", "type": "string"}}
                    ],
                    "name": "anchorRecord",
                    "outputs": [],
                    "stateMutability": "nonpayable",
                    "type": "function"
                }}
            ];
            
            // Create contract instance with MetaMask provider
            const metamaskWeb3 = new Web3(window.ethereum);
            const contract = new metamaskWeb3.eth.Contract(contractABI, contractAddress);
            
            // Prepare transaction data
            const reportId = "file_" + Date.now();
            const submittedBy = accounts[0];
            
            console.log("📝 Transaction details:");
            console.log("   Report ID:", reportId);
            console.log("   File Hash:", "{file_hash}");
            console.log("   MIME Type:", "{mime_type}");
            console.log("   Submitted By:", submittedBy);
            
            // Execute transaction
            console.log("🚀 Sending transaction...");
            const result = await contract.methods.anchorRecord(
                reportId,
                "{file_hash}",
                "{mime_type}",
                submittedBy
            ).send({{ from: accounts[0] }});
            
            console.log("✅ SUCCESS! Transaction completed:");
            console.log("   Transaction Hash:", result.transactionHash);
            console.log("   Block Number:", result.blockNumber);
            console.log("   Gas Used:", result.gasUsed);
            
            // Success notification
            console.log("%c🎉 FILE SUCCESSFULLY ANCHORED ON BLOCKCHAIN! 🎉", "color: green; font-size: 16px; font-weight: bold;");
            console.log("🔗 View on Etherscan:", "https://sepolia.etherscan.io/tx/" + result.transactionHash);
            
            // Store reportId for future verification
            console.log("\\n📋 IMPORTANT - Save this for verification:");
            console.log("Report ID:", reportId);
            console.log("File Hash:", "{file_hash}");
            console.log("\\n💡 To verify this file later, you'll need the Report ID above!");
            
            // Store in localStorage for easy access
            const anchorData = {{
                reportId: reportId,
                fileHash: "{file_hash}",
                fileName: "{filename}",
                mimeType: "{mime_type}",
                txHash: result.transactionHash,
                blockNumber: result.blockNumber,
                submittedBy: submittedBy,
                timestamp: new Date().toISOString()
            }};
            
            localStorage.setItem('anchor_' + "{file_hash}", JSON.stringify(anchorData));
            console.log("✅ Anchor data saved to localStorage for verification");
            
        }} else {{
            console.error("❌ MetaMask not detected! Please install MetaMask extension.");
        }}
        
    }} catch (error) {{
        console.error("❌ Error during anchoring:", error);
        console.log("💡 Common solutions:");
        console.log("   • Make sure MetaMask is unlocked");
        console.log("   • Check you're on Sepolia network");
        console.log("   • Ensure you have enough SepoliaETH for gas");
    }}
}}
"""
    return script

def generate_verification_script(file_hash, expected_hash=None):
    """Generate comprehensive verification script that checks blockchain"""
    primary_rpc = RPC_ENDPOINTS[0]
    
    script = f"""
// 🔍 Digital Proof of Integrity - Blockchain Verification Script
// File Hash: {file_hash}

console.log("🔍 Starting blockchain verification...");
console.log("File Hash: {file_hash}");

if (typeof Web3 === 'undefined') {{
    console.log("📦 Loading Web3 library...");
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{ 
        console.log("✅ Web3 loaded successfully");
        executeVerification(); 
    }};
    script.onerror = function() {{
        console.error("❌ Failed to load Web3");
    }};
    document.head.appendChild(script);
}} else {{
    console.log("✅ Web3 already available");
    executeVerification();
}}

async function executeVerification() {{
    try {{
        console.log("🌐 Connecting to Sepolia network...");
        const web3 = new Web3('{primary_rpc}');
        
        // Check connection
        const blockNumber = await web3.eth.getBlockNumber();
        const chainId = await web3.eth.getChainId();
        console.log("✅ Connected! Latest block:", blockNumber);
        console.log("✅ Chain ID:", chainId, "(Sepolia)");
        
        // Contract setup for verification
        const contractABI = [
            {{
                "inputs": [
                    {{"internalType": "string", "name": "reportId", "type": "string"}},
                    {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
                ],
                "name": "verifyIntegrity",
                "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
                "stateMutability": "view",
                "type": "function"
            }},
            {{
                "inputs": [],
                "name": "getTotalRecords",
                "outputs": [{{"internalType": "uint256", "name": "", "type": "uint256"}}],
                "stateMutability": "view",
                "type": "function"
            }},
            {{
                "inputs": [
                    {{"internalType": "string", "name": "", "type": "string"}}
                ],
                "name": "records",
                "outputs": [
                    {{"internalType": "string", "name": "reportId", "type": "string"}},
                    {{"internalType": "string", "name": "fileHashSha256", "type": "string"}},
                    {{"internalType": "string", "name": "mimeType", "type": "string"}},
                    {{"internalType": "address", "name": "submittedBy", "type": "address"}},
                    {{"internalType": "uint256", "name": "timestamp", "type": "uint256"}}
                ],
                "stateMutability": "view",
                "type": "function"
            }}
        ];
        
        const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
        
        console.log("📊 Getting total records...");
        const totalRecords = await contract.methods.getTotalRecords().call();
        console.log("Total records on blockchain:", totalRecords.toString());
        
        console.log("🔍 Searching for hash on blockchain...");
        console.log("Target hash: {file_hash}");
        
        let found = false;
        let foundRecord = null;
        
        // Method 1: Check localStorage for previously anchored files
        console.log("📋 Checking localStorage for anchor data...");
        const storedData = localStorage.getItem('anchor_{file_hash}');
        if (storedData) {{
            const anchorData = JSON.parse(storedData);
            console.log("✅ Found anchor data in localStorage:");
            console.log("   Report ID:", anchorData.reportId);
            console.log("   Transaction:", anchorData.txHash);
            console.log("   Block:", anchorData.blockNumber);
            
            // Verify using the stored reportId
            try {{
                const verificationResult = await contract.methods.verifyIntegrity(anchorData.reportId, "{file_hash}").call();
                if (verificationResult) {{
                    found = true;
                    foundRecord = anchorData;
                    console.log("✅ Blockchain verification successful with stored reportId!");
                }}
            }} catch (e) {{
                console.log("⚠️ Stored reportId verification failed:", e.message);
            }}
        }} else {{
            console.log("ℹ️ No localStorage data found for this hash");
        }}
        
        // Method 2: Search through contract events (if MetaMask available)
        if (!found && typeof window.ethereum !== 'undefined') {{
            console.log("🦊 Using MetaMask for event log search...");
            try {{
                const accounts = await window.ethereum.request({{ method: 'eth_requestAccounts' }});
                const metamaskWeb3 = new Web3(window.ethereum);
                const metamaskContract = new metamaskWeb3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
                
                console.log("🔍 Searching event logs for hash...");
                
                // Search for RecordAnchored events with our hash
                // Note: This requires the contract to emit events properly
                const currentBlock = await metamaskWeb3.eth.getBlockNumber();
                const fromBlock = Math.max(0, currentBlock - 10000); // Search last 10k blocks
                
                console.log(`📊 Searching blocks ${{fromBlock}} to ${{currentBlock}}...`);
                
                // This is a simplified search - in practice you'd filter events properly
                console.log("ℹ️ Event log search would require proper event filtering");
                console.log("💡 For now, we'll try alternative verification methods");
                
            }} catch (e) {{
                console.log("ℹ️ MetaMask search failed:", e.message);
            }}
        }}
        
        // Method 3: Try common reportId patterns
        if (!found) {{
            console.log("🔍 Trying common reportId patterns...");
            
            const commonPatterns = [
                "file_verification",
                "file_" + "{file_hash}".substring(0, 8),
                "{file_hash}",
                "anchor_" + Date.now().toString().substring(0, 10)
            ];
            
            for (const pattern of commonPatterns) {{
                try {{
                    const verificationResult = await contract.methods.verifyIntegrity(pattern, "{file_hash}").call();
                    if (verificationResult) {{
                        found = true;
                        foundRecord = {{ reportId: pattern }};
                        console.log(`✅ Found with pattern: ${{pattern}}`);
                        break;
                    }}
                }} catch (e) {{
                    // Continue trying other patterns
                }}
            }}
        }}
        
        // Method 4: Alternative - Check if hash exists in recent transactions
        if (!found) {{
            console.log("🔍 Alternative verification method...");
            console.log("💡 Checking recent blockchain activity...");
            
            try {{
                // Get total records to see if blockchain is active
                const totalRecords = await contract.methods.getTotalRecords().call();
                console.log("📊 Total records on blockchain:", totalRecords.toString());
                
                if (parseInt(totalRecords) > 0) {{
                    console.log("✅ Blockchain has records - file may be anchored");
                    console.log("ℹ️ Unable to find exact match with current search methods");
                    console.log("💡 Recommendation: Use the reportId from anchoring transaction");
                }} else {{
                    console.log("📭 No records found on blockchain yet");
                }}
            }} catch (e) {{
                console.log("❌ Could not check total records:", e.message);
            }}
        }}
        
        # Final verification result
        if (found && foundRecord) {{
            console.log("%c🎉 VERIFICATION SUCCESSFUL! 🎉", "color: green; font-size: 16px; font-weight: bold;");
            console.log("✅ File hash found on blockchain!");
            console.log("🔒 File integrity confirmed - this file has been anchored");
            
            if (foundRecord.reportId) {{
                console.log("📋 Found with Report ID:", foundRecord.reportId);
            }}
            if (foundRecord.txHash) {{
                console.log("🔗 Transaction:", foundRecord.txHash);
                console.log("🔗 View on Etherscan:", "https://sepolia.etherscan.io/tx/" + foundRecord.txHash);
            }}
        }} else {{
            console.log("%c🔍 VERIFICATION STATUS: UNKNOWN 🔍", "color: orange; font-size: 16px; font-weight: bold;");
            console.log("⚠️ Could not definitively verify hash on blockchain");
            console.log("\\n💡 Possible reasons:");
            console.log("   • File not yet anchored on blockchain");
            console.log("   • Need exact reportId from anchoring transaction");
            console.log("   • Search method limitations (try localStorage check)");
            console.log("\\n🛠️ Verification tips:");
            console.log("   • Check browser localStorage: localStorage.getItem('anchor_{file_hash}')");
            console.log("   • Use reportId from anchoring transaction");
            console.log("   • Verify the file was successfully anchored first");
        }}
        
        console.log("\\n📋 Verification Summary:");
        console.log("   Contract Address: {CONTRACT_ADDRESS}");
        console.log("   Total Records: " + totalRecords);
        console.log("   Target Hash: {file_hash}");
        console.log("   Network: Sepolia (Chain ID: " + chainId + ")");
        console.log("\\n💾 localStorage Check:");
        console.log("   Run: localStorage.getItem('anchor_{file_hash}')");
        console.log("   To see stored anchor data for this file");
        
    }} catch (error) {{
        console.error("❌ Verification error:", error);
        console.log("💡 Troubleshooting:");
        console.log("   • Check internet connection");
        console.log("   • Verify contract address");
        console.log("   • Try again in a moment");
        console.log("   • Check if file was actually anchored first");
    }}
}}
"""
    return script

def generate_stored_data_check_script():
    """Generate script to check stored anchor data"""
    script = """
// 📋 Check Stored Anchor Data
console.log("📋 Checking all stored anchor data...");

// Get all anchor data from localStorage
const anchorKeys = Object.keys(localStorage).filter(key => key.startsWith('anchor_'));

if (anchorKeys.length > 0) {
    console.log(`✅ Found ${anchorKeys.length} stored anchor record(s):`);
    
    anchorKeys.forEach((key, index) => {
        const data = JSON.parse(localStorage.getItem(key));
        console.log(`\\n${index + 1}. ${data.fileName}`);
        console.log(`   Report ID: ${data.reportId}`);
        console.log(`   File Hash: ${data.fileHash}`);
        console.log(`   Transaction: ${data.txHash}`);
        console.log(`   Block: ${data.blockNumber}`);
        console.log(`   Timestamp: ${data.timestamp}`);
    });
    
    console.log("\\n💡 To verify a specific file, use its Report ID in the verification script");
} else {
    console.log("📭 No stored anchor data found");
    console.log("💡 Anchor a file first to see stored data here");
}

console.log("\\n🧹 To clear all stored data: localStorage.clear()");
"""
    return script

def generate_exact_verification_script(file_hash, report_id):
    """Generate verification script with exact reportId"""
    primary_rpc = RPC_ENDPOINTS[0]
    
    script = f"""
// 🎯 Exact Verification Script
// File Hash: {file_hash}
// Report ID: {report_id}

console.log("🎯 Starting exact verification...");
console.log("File Hash: {file_hash}");
console.log("Report ID: {report_id}");

if (typeof Web3 === 'undefined') {{
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{ executeExactVerification(); }};
    document.head.appendChild(script);
}} else {{
    executeExactVerification();
}}

async function executeExactVerification() {{
    try {{
        const web3 = new Web3('{primary_rpc}');
        
        const contractABI = [
            {{
                "inputs": [
                    {{"internalType": "string", "name": "reportId", "type": "string"}},
                    {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
                ],
                "name": "verifyIntegrity",
                "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
                "stateMutability": "view",
                "type": "function"
            }}
        ];
        
        const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
        
        console.log("🔍 Verifying with exact reportId...");
        const result = await contract.methods.verifyIntegrity("{report_id}", "{file_hash}").call();
        
        if (result) {{
            console.log("%c✅ VERIFICATION SUCCESSFUL! ✅", "color: green; font-size: 16px; font-weight: bold;");
            console.log("🔒 File integrity confirmed!");
            console.log("📋 Report ID: {report_id}");
            console.log("🔗 File Hash: {file_hash}");
        }} else {{
            console.log("%c❌ VERIFICATION FAILED! ❌", "color: red; font-size: 16px; font-weight: bold;");
            console.log("⚠️ File not found with this Report ID");
        }}
        
    }} catch (error) {{
        console.error("❌ Verification error:", error);
    }}
}}
"""
    return script

def verify_with_blockchain(file_hash):
    """Verify file hash against blockchain records using Web3 with proper error handling"""
    if not st.session_state.get('blockchain_connected', False):
        return False, "No blockchain connection available"
    
    try:
        w3 = st.session_state.web3_instance
        
        # Contract ABI for verification
        verify_abi = [
            {
                "inputs": [
                    {"internalType": "string", "name": "reportId", "type": "string"},
                    {"internalType": "string", "name": "fileHashSha256", "type": "string"}
                ],
                "name": "verifyIntegrity",
                "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getTotalRecords",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        # Use checksum address
        contract = w3.eth.contract(address=CONTRACT_ADDRESS_CHECKSUM, abi=verify_abi)
        
        # Get total records for context
        try:
            total_records = contract.functions.getTotalRecords().call()
        except Exception as e:
            return False, f"Contract call failed: {str(e)[:100]}... Use console script instead"
        
        # Try verification with common patterns (simplified approach)
        test_patterns = [
            f"file_{file_hash[:8]}",
            f"anchor_{file_hash[:10]}",
            "file_verification",
            file_hash[:16]
        ]
        
        for pattern in test_patterns:
            try:
                verification_result = contract.functions.verifyIntegrity(pattern, file_hash).call()
                if verification_result:
                    return True, f"Found with pattern '{pattern}'. Total records: {total_records}"
            except:
                continue
        
        return False, f"Not found with simple patterns. Total records: {total_records}. Use console script for comprehensive search."
        
    except Exception as e:
        error_msg = str(e)
        if "checksum" in error_msg.lower():
            return False, f"Address checksum error. Use console script instead: {error_msg[:100]}"
        return False, f"Blockchain error: {error_msg[:100]}... Use console script for better results."

def generate_metamask_connection_script():
    """Generate script to test MetaMask connection"""
    script = f"""
// 🦊 MetaMask Connection Test
console.log("🦊 Testing MetaMask connection...");

if (typeof window.ethereum !== 'undefined') {{
    console.log("✅ MetaMask detected!");
    
    // Request connection
    window.ethereum.request({{ method: 'eth_requestAccounts' }})
        .then(accounts => {{
            console.log("✅ MetaMask connected!");
            console.log("Account:", accounts[0]);
            
            // Check network
            return window.ethereum.request({{ method: 'eth_chainId' }});
        }})
        .then(chainId => {{
            console.log("Current Chain ID:", chainId);
            
            if (chainId === '0xaa36a7') {{
                console.log("✅ On Sepolia network!");
            }} else {{
                console.log("⚠️ Not on Sepolia. Switching...");
                return window.ethereum.request({{
                    method: 'wallet_switchEthereumChain',
                    params: [{{ chainId: '0xaa36a7' }}],
                }});
            }}
        }})
        .then(() => {{
            console.log("🎉 MetaMask setup complete!");
            console.log("Ready for blockchain transactions!");
        }})
        .catch(error => {{
            console.error("❌ MetaMask error:", error);
        }});
}} else {{
    console.error("❌ MetaMask not detected!");
    console.log("💡 Please install MetaMask extension");
}}
"""
    return script

# Initialize session state
if 'anchored_files' not in st.session_state:
    st.session_state.anchored_files = {}
if 'console_scripts' not in st.session_state:
    st.session_state.console_scripts = {}

# Main UI
st.title("🔐 Digital Proof of Integrity")
st.caption("**Working RPC Endpoints**: Tested Sepolia connections for reliable blockchain access")

# Connection Status Section
st.subheader("🌐 Network Connection Status")

# Test connection on page load
with st.spinner("🔄 Testing Sepolia connection..."):
    connected, active_rpc, latest_block, error, w3_instance = test_blockchain_connection()
    
    if connected:
        # Store connection details in session state
        st.session_state.blockchain_connected = True
        st.session_state.web3_instance = w3_instance
        st.session_state.active_rpc = active_rpc
        
        col_status1, col_status2, col_status3 = st.columns([1, 1, 1])
        
        with col_status1:
            st.success("✅ **Connected to Sepolia**")
            st.metric("📦 Latest Block", f"{latest_block:,}")
        
        with col_status2:
            rpc_name = active_rpc.split('//')[1].split('.')[0]
            st.info(f"🔗 **Active RPC**: {rpc_name}")
            
            # Get contract stats
            total_records, contract_error = get_contract_stats(w3_instance)
            
            if total_records is not None:
                st.metric("📁 Files Anchored", total_records)
            else:
                st.metric("📁 Files Anchored", "Error")
        
        with col_status3:
            st.metric("📍 Contract", f"{CONTRACT_ADDRESS[:10]}...")
            st.info("🔧 **Ready for transactions**")
            
        st.success("🎯 **All systems operational** - Ready for file anchoring!")
    else:
        st.session_state.blockchain_connected = False
        st.error(f"❌ **Cannot connect to Sepolia network**")
        st.warning(f"🔍 Error: {error}")
        st.info("💡 Please check your internet connection and try again")

st.divider()

# Previous Sessions Section
st.subheader("📂 Previously Anchored Files")
st.caption("Files anchored in previous browser sessions (stored in localStorage)")

if st.button("🔍 **Check Previous Sessions**", key="check_previous"):
    previous_files_script = f"""
// 📂 Check all previously anchored files from localStorage
console.log("📂 Checking all previously anchored files...");
console.log("=====================================");

// Get all anchor data from localStorage
const anchorKeys = Object.keys(localStorage).filter(key => key.startsWith('anchor_'));

if (anchorKeys.length === 0) {{
    console.log("ℹ️ No previously anchored files found in localStorage");
}} else {{
    console.log(`🔍 Found ${{anchorKeys.length}} previously anchored files:`);
    console.log("");
    
    anchorKeys.forEach((key, index) => {{
        try {{
            const data = JSON.parse(localStorage.getItem(key));
            console.log(`📄 File #${{index + 1}}:`);
            console.log(`   📋 Report ID: ${{data.reportId}}`);
            console.log(`   🔗 Hash: ${{data.hash}}`);
            console.log(`   📅 Anchored: ${{data.timestamp}}`);
            console.log(`   📊 File Size: ${{data.fileSize}} bytes`);
            console.log(`   📝 Type: ${{data.fileType}}`);
            console.log(`   💾 Storage Key: ${{key}}`);
            console.log("   ---");
        }} catch (e) {{
            console.error(`❌ Error reading ${{key}}:`, e);
        }}
    }});
    
    console.log("");
    console.log("🔧 Commands to verify any of these files:");
    console.log("1. Use Report ID with verifyIntegrity(reportId, hash)");
    console.log("2. Re-upload the same file to auto-verify");
    console.log("3. Copy the hash and use verification scripts above");
}}

console.log("");
console.log("🧹 To clear all stored data: localStorage.clear()");
"""
    
    try:
        pyperclip.copy(previous_files_script)
        st.success("✅ **Previous sessions script copied!** Paste in browser console to see all anchored files")
        with st.expander("📋 **What this script does**"):
            st.write("• Scans browser localStorage for all anchored files")
            st.write("• Shows Report IDs, hashes, timestamps, and file details")
            st.write("• Provides verification commands for each file")
            st.write("• Works across all previous browser sessions")
    except:
        st.error("❌ Copy failed - manually copy the script")

# Show current session data
with st.expander("💾 **Current Session Data**"):
    st.write("Files anchored in this session will appear here after anchoring.")
    if 'current_session_files' not in st.session_state:
        st.session_state.current_session_files = []
    
    if st.session_state.current_session_files:
        for idx, file_info in enumerate(st.session_state.current_session_files):
            st.write(f"**File {idx+1}:** {file_info.get('name', 'Unknown')}")
            st.write(f"**Hash:** `{file_info.get('hash', 'N/A')}`")
            st.write(f"**Report ID:** `{file_info.get('report_id', 'N/A')}`")
            st.write("---")
    else:
        st.info("No files anchored in current session yet")

st.divider()

# File Upload Section
st.subheader("📁 File Upload & Hash Generation")

uploaded_file = st.file_uploader(
    "Choose a file to anchor on blockchain",
    type=None,
    help="Upload any file to generate its SHA256 hash and create blockchain proof"
)

if uploaded_file is not None:
    # Read file content
    file_content = uploaded_file.read()
    file_hash = calculate_sha256(file_content)
    
    # Display file info
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.success("✅ **File processed successfully!**")
        st.write(f"**📄 Filename:** {uploaded_file.name}")
        st.write(f"**📊 Size:** {len(file_content):,} bytes")
        st.write(f"**🏷️ Type:** {uploaded_file.type}")
    
    with col2:
        st.info("🔐 **SHA256 Hash**")
        st.code(file_hash, language="text")
        if st.button("📋 Copy Hash", key="copy_hash"):
            try:
                pyperclip.copy(file_hash)
                st.success("✅ Hash copied to clipboard!")
            except:
                st.warning("⚠️ Please copy manually")
    
    st.divider()
    
    # Console Script Generation Section
    st.subheader("🚀 Automated Console Script")
    
    if st.button("🎯 **Generate Console Script**", type="primary"):
        with st.spinner("🔧 Generating automated console script..."):
            script = generate_console_script(file_hash, uploaded_file.name, uploaded_file.type or "application/octet-stream")
            
            # Store in session state
            st.session_state.console_scripts[file_hash] = {
                'script': script,
                'filename': uploaded_file.name,
                'generated_at': datetime.now().isoformat()
            }
            
            # Track in current session files
            if 'current_session_files' not in st.session_state:
                st.session_state.current_session_files = []
            
            # Add to current session if not already there
            file_exists = any(f.get('hash') == file_hash for f in st.session_state.current_session_files)
            if not file_exists:
                st.session_state.current_session_files.append({
                    'name': uploaded_file.name,
                    'hash': file_hash,
                    'report_id': f"file_{int(datetime.now().timestamp() * 1000)}",
                    'size': len(file_content),
                    'type': uploaded_file.type or "application/octet-stream",
                    'anchored_at': datetime.now().isoformat()
                })
            
            st.success("✅ **Console script generated successfully!**")
            
            # Display instructions
            st.info("""
            **📋 Instructions:**
            1. **Copy** the script below (use Copy button)
            2. **Open** browser console (F12 → Console tab)
            3. **Paste** and press Enter
            4. **Follow** MetaMask prompts
            5. **Confirm** transaction
            """)
            
            # Script display with copy button
            col_script1, col_script2 = st.columns([4, 1])
            
            with col_script1:
                st.code(script, language="javascript")
            
            with col_script2:
                st.write("")
                st.write("")
                if st.button("📋 **Copy Script**", key=f"copy_script_{file_hash}"):
                    try:
                        pyperclip.copy(script)
                        st.success("✅ Script copied!")
                        st.balloons()
                    except:
                        st.warning("⚠️ Please copy manually")
                
                if st.session_state.blockchain_connected:
                    st.success("🌐 **Ready**")
                else:
                    st.warning("⚠️ **Offline Mode**")

# Verification Section
st.divider()
st.subheader("🔍 Advanced File Verification & Blockchain Search")

# Stored Data Check Section
col_stored1, col_stored2 = st.columns([1, 1])

with col_stored1:
    st.info("**📋 Check Stored Anchor Data**")
    st.write("View all files anchored in this browser session")
    
    if st.button("📋 **Check Stored Data**"):
        stored_script = generate_stored_data_check_script()
        
        with st.expander("📜 Stored Data Check Script"):
            st.code(stored_script, language="javascript")
            
            if st.button("📋 **Copy Stored Data Script**", key="copy_stored"):
                try:
                    pyperclip.copy(stored_script)
                    st.success("✅ Script copied!")
                except:
                    st.warning("⚠️ Please copy manually")

with col_stored2:
    st.warning("**💡 Verification Tips**")
    st.write("• Check stored data first")
    st.write("• Use exact Report ID for verification") 
    st.write("• localStorage saves anchor details")
    st.write("• Report ID format: `file_[timestamp]`")

st.divider()

col_verify1, col_verify2 = st.columns([1, 1])

with col_verify1:
    st.write("**Upload file to verify:**")
    verify_file = st.file_uploader(
        "Choose file for verification",
        type=None,
        key="verify_upload",
        help="Upload a file to verify its integrity against blockchain records"
    )

with col_verify2:
    st.write("**Or enter hash to search:**")
    search_hash = st.text_input(
        "SHA256 hash to search",
        placeholder="Enter SHA256 hash to search on blockchain...",
        help="Enter a hash to search for on the blockchain"
    )

if verify_file is not None:
    verify_content = verify_file.read()
    verify_hash = calculate_sha256(verify_content)
    
    col_hash1, col_hash2 = st.columns([2, 1])
    
    with col_hash1:
        st.info(f"**File Hash:** `{verify_hash}`")
    
    with col_hash2:
        if st.button("📋 Copy Hash", key="copy_verify_hash"):
            try:
                pyperclip.copy(verify_hash)
                st.success("✅ Copied!")
            except:
                st.warning("⚠️ Copy manually")
    
    # Blockchain verification
    st.subheader("🌐 Blockchain Verification")
    
    col_verify_btn1, col_verify_btn2 = st.columns([1, 1])
    
    with col_verify_btn1:
        if st.button("🔍 **Verify on Blockchain**", type="primary"):
            if st.session_state.get('blockchain_connected', False):
                with st.spinner("🔍 Searching blockchain for hash..."):
                    verified, message = verify_with_blockchain(verify_hash)
                    
                    if verified:
                        st.success("✅ **FOUND ON BLOCKCHAIN!**")
                        st.success("🔒 File integrity confirmed!")
                    else:
                        st.warning("🔍 **Hash not found on blockchain**")
                        st.info("💡 File may not be anchored yet")
                    
                    st.info(f"📋 Details: {message}")
            else:
                st.error("❌ No blockchain connection")
                st.info("🔄 Refresh page to retry connection")
    
    with col_verify_btn2:
        if st.button("� **Generate Verification Script**"):
            verify_script = generate_verification_script(verify_hash)
            
            st.success("✅ **Blockchain verification script generated!**")
            
            with st.expander("📜 Verification Script"):
                st.code(verify_script, language="javascript")
                
                if st.button("📋 **Copy Verification Script**", key="copy_verify_script"):
                    try:
                        pyperclip.copy(verify_script)
                        st.success("✅ Script copied!")
                    except:
                        st.warning("⚠️ Please copy manually")

# Search by hash
if search_hash:
    st.subheader(f"🔍 Blockchain Search Results")
    
    col_search1, col_search2 = st.columns([1, 1])
    
    with col_search1:
        if st.button("🌐 **Search Blockchain**", type="primary"):
            if st.session_state.get('blockchain_connected', False):
                with st.spinner("🔍 Searching blockchain..."):
                    verified, message = verify_with_blockchain(search_hash)
                    
                    if verified:
                        st.success("✅ **HASH FOUND ON BLOCKCHAIN!**")
                        st.success("🔒 This hash exists in blockchain records!")
                    else:
                        st.warning("🔍 **Hash not found**")
                        st.info("💡 Hash may not be anchored or search limitations apply")
                    
                    st.info(f"📋 {message}")
            else:
                st.error("❌ No blockchain connection")
    
    with col_search2:
        if st.button("📜 **Generate Search Script**"):
            search_script = generate_verification_script(search_hash)
            
            with st.expander("📜 Search Script"):
                st.code(search_script, language="javascript")
                
                if st.button("📋 **Copy Search Script**", key="copy_search_script"):
                    try:
                        pyperclip.copy(search_script)
                        st.success("✅ Script copied!")
                    except:
                        st.warning("⚠️ Please copy manually")

# MetaMask Connection Test Section
st.divider()
st.subheader("🦊 MetaMask Connection Test")

col_metamask1, col_metamask2 = st.columns([1, 1])

with col_metamask1:
    st.info("**Test MetaMask Connection**")
    st.write("Verify that MetaMask is properly connected and on Sepolia network")
    
    if st.button("🦊 **Test MetaMask**", type="secondary"):
        metamask_script = generate_metamask_connection_script()
        
        st.success("✅ **MetaMask test script generated!**")
        
        with st.expander("📜 MetaMask Test Script"):
            st.code(metamask_script, language="javascript")
            
            if st.button("📋 **Copy MetaMask Test**", key="copy_metamask_test"):
                try:
                    pyperclip.copy(metamask_script)
                    st.success("✅ Script copied!")
                except:
                    st.warning("⚠️ Please copy manually")

with col_metamask2:
    st.warning("**Instructions:**")
    st.write("1. Copy the MetaMask test script")
    st.write("2. Open browser console (F12)")
    st.write("3. Paste and run the script")
    st.write("4. Follow MetaMask prompts")
    st.write("5. Verify Sepolia network connection")

# Blockchain Stats Section
st.divider()
st.subheader("📊 Blockchain Statistics")

if st.session_state.get('blockchain_connected', False):
    if st.button("📊 **Get Blockchain Stats**", type="primary"):
        with st.spinner("📊 Fetching blockchain statistics..."):
            try:
                # Use the established connection
                w3 = st.session_state.web3_instance
                
                st.success("✅ **Using established connection**")
                
                # Network information
                col_net1, col_net2 = st.columns([1, 1])
                
                with col_net1:
                    chain_id = w3.eth.chain_id
                    latest_block = w3.eth.block_number
                    st.metric("🌐 Chain ID", chain_id)
                    st.metric("📦 Latest Block", f"{latest_block:,}")
                
                with col_net2:
                    gas_price = w3.eth.gas_price
                    gas_gwei = w3.from_wei(gas_price, 'gwei')
                    st.metric("⛽ Gas Price", f"{gas_gwei:.2f} gwei")
                    st.metric("🔗 RPC", st.session_state.active_rpc.split('//')[1].split('.')[0])
                
                # Contract statistics
                total_records, contract_error = get_contract_stats(w3)
                
                st.divider()
                st.subheader("📋 Contract Data")
                
                col_contract1, col_contract2 = st.columns([1, 1])
                with col_contract1:
                    if total_records is not None:
                        st.metric("📁 Total Files", total_records)
                        st.metric("📍 Contract Status", "✅ Active")
                    else:
                        st.metric("📁 Total Files", "Error")
                        st.metric("📍 Contract Status", "⚠️ Issue")
                
                with col_contract2:
                    st.metric("🔧 Functions", "3 Available")
                    st.info("✅ anchorRecord()")
                    st.info("✅ verifyIntegrity()")
                    st.info("✅ getTotalRecords()")
                
                if total_records is not None:
                    if total_records > 0:
                        st.success(f"🎉 **{total_records} files anchored** on the blockchain!")
                    else:
                        st.info("💡 No files anchored yet. Upload your first file!")
                else:
                    st.warning("⚠️ Contract function error: {contract_error}")
                    
            except Exception as e:
                st.error(f"❌ Error fetching stats: {str(e)}")
                st.info("💡 Connection might have been lost. Try refreshing the page.")
else:
    st.warning("⚠️ **No blockchain connection** - Cannot fetch live statistics")
    st.info("🔄 Refresh the page to retry connection")

# Anchored Files History Section
st.divider()
st.subheader("📚 Anchored Files History")

if st.session_state.console_scripts:
    st.success(f"📁 **{len(st.session_state.console_scripts)} files processed** in this session")
    
    for file_hash, script_data in st.session_state.console_scripts.items():
        with st.expander(f"📄 {script_data['filename']} - {script_data['generated_at'][:19]}"):
            col_hist1, col_hist2 = st.columns([2, 1])
            
            with col_hist1:
                st.write(f"**Filename:** {script_data['filename']}")
                st.write(f"**Hash:** `{file_hash}`")
                st.write(f"**Generated:** {script_data['generated_at'][:19]}")
            
            with col_hist2:
                if st.button(f"📋 Copy Script", key=f"copy_hist_{file_hash[:8]}"):
                    try:
                        pyperclip.copy(script_data['script'])
                        st.success("✅ Script copied!")
                    except:
                        st.warning("⚠️ Copy manually")
                
                if st.button(f"🔍 Verify", key=f"verify_hist_{file_hash[:8]}"):
                    verify_script = generate_verification_script(file_hash)
                    
                    try:
                        pyperclip.copy(verify_script)
                        st.success("✅ Verification script copied!")
                        st.info("📜 Paste in browser console to verify")
                    except:
                        st.warning("⚠️ Copy manually")
else:
    st.info("📝 No files anchored in this session yet")
    st.write("Upload a file and generate a console script to see it here!")

# Advanced Features Section
st.divider()
st.subheader("🔧 Advanced Features")

col_adv1, col_adv2, col_adv3 = st.columns([1, 1, 1])

with col_adv1:
    st.info("**🌐 Blockchain Explorer**")
    if st.button("🔗 **View Contract on Etherscan**"):
        etherscan_url = f"https://sepolia.etherscan.io/address/{CONTRACT_ADDRESS}"
        st.markdown(f"[Open Contract on Etherscan]({etherscan_url})")

with col_adv2:
    st.info("**🔄 Batch Operations**")
    if st.button("📊 **Export Session Data**"):
        if st.session_state.console_scripts:
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'contract_address': CONTRACT_ADDRESS,
                'files': st.session_state.console_scripts
            }
            
            json_data = json.dumps(session_data, indent=2)
            st.download_button(
                label="💾 Download Session JSON",
                data=json_data,
                file_name=f"blockchain_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        else:
            st.warning("⚠️ No session data to export")

with col_adv3:
    st.info("**🧹 Session Management**")
    if st.button("🗑️ **Clear Session**"):
        st.session_state.console_scripts = {}
        st.session_state.anchored_files = {}
        st.success("✅ Session cleared!")
        st.rerun()

# Footer
st.divider()
st.markdown("""
**🔐 Digital Proof of Integrity System**
- **Contract Address:** `{}`
- **Network:** Sepolia Testnet (Chain ID: 11155111)
- **RPC Endpoints:** {} working endpoints tested
- **Status:** Production Ready ✅

*This system uses tested and verified RPC endpoints for reliable blockchain connectivity.*
""".format(CONTRACT_ADDRESS, len(RPC_ENDPOINTS)))

# Quick Verification Section - WORKING SCRIPTS
if verify_file is not None:
    st.divider()
    st.subheader("🚀 **WORKING VERIFICATION SCRIPTS**")
    
    # Generate all verification scripts immediately
    verify_hash = calculate_sha256(verify_file.read())
    
    col_work1, col_work2 = st.columns([1, 1])
    
    with col_work1:
        st.success(f"**File Hash:** `{verify_hash}`")
        
        # Smart verification script
        smart_script = f"""
// 🔍 WORKING Verification Script for: {verify_file.name}
// Hash: {verify_hash}

console.log("🚀 Starting verification...");

if (typeof Web3 === 'undefined') {{
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{ executeVerification(); }};
    document.head.appendChild(script);
}} else {{
    executeVerification();
}}

async function executeVerification() {{
    try {{
        const web3 = new Web3('https://sepolia.gateway.tenderly.co');
        console.log("✅ Connected to Sepolia");
        
        // Check localStorage first
        const stored = localStorage.getItem('anchor_{verify_hash}');
        if (stored) {{
            const data = JSON.parse(stored);
            console.log("✅ Found anchor data:", data.reportId);
            
            // Verify with stored reportId
            const contractABI = [{{
                "inputs": [
                    {{"internalType": "string", "name": "reportId", "type": "string"}},
                    {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
                ],
                "name": "verifyIntegrity",
                "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
                "stateMutability": "view",
                "type": "function"
            }}];
            
            const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
            const result = await contract.methods.verifyIntegrity(data.reportId, '{verify_hash}').call();
            
            if (result) {{
                console.log("%c🎉 VERIFICATION SUCCESSFUL! 🎉", "color: green; font-size: 18px; font-weight: bold;");
                console.log("✅ File integrity confirmed!");
                console.log("📋 Report ID:", data.reportId);
                console.log("🔗 Transaction:", data.txHash);
            }} else {{
                console.log("%c❌ VERIFICATION FAILED!", "color: red; font-size: 18px;");
            }}
        }} else {{
            console.log("⚠️ No localStorage data found");
            console.log("💡 Please anchor this file first or check with exact Report ID");
            
            // Try to get total records
            const contractABI = [{{
                "inputs": [],
                "name": "getTotalRecords", 
                "outputs": [{{"internalType": "uint256", "name": "", "type": "uint256"}}],
                "stateMutability": "view",
                "type": "function"
            }}];
            
            const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
            const total = await contract.methods.getTotalRecords().call();
            console.log("📊 Total records on blockchain:", total.toString());
        }}
    }} catch (error) {{
        console.error("❌ Verification error:", error);
    }}
}}
"""
        
        if st.button("🚀 **Copy Smart Verification Script**", type="primary"):
            try:
                pyperclip.copy(smart_script)
                st.success("✅ **Script copied to clipboard!**")
                st.balloons()
                st.info("📋 **Instructions:** Open browser console (F12) and paste the script")
            except:
                st.error("❌ Copy failed - please copy manually from below")
        
        # Always show the script
        with st.expander("📜 **Smart Verification Script** (Copy This!)", expanded=True):
            st.code(smart_script, language="javascript")
    
    with col_work2:
        # Check stored data script
        stored_check_script = """
// 📋 Check All Stored Anchor Data
console.log("📋 Checking stored anchor data...");

const keys = Object.keys(localStorage).filter(k => k.startsWith('anchor_'));
if (keys.length > 0) {
    console.log(`✅ Found ${keys.length} anchored file(s):`);
    keys.forEach((key, i) => {
        const data = JSON.parse(localStorage.getItem(key));
        console.log(`${i+1}. ${data.fileName}`);
        console.log(`   Report ID: ${data.reportId}`);
        console.log(`   Hash: ${data.fileHash}`);
        console.log(`   TX: ${data.txHash}`);
    });
} else {
    console.log("📭 No stored anchor data found");
}
"""
        
        if st.button("📋 **Check Stored Files**", type="secondary"):
            try:
                pyperclip.copy(stored_check_script)
                st.success("✅ **Stored data script copied!**")
                st.info("📋 Paste in console to see all anchored files")
            except:
                st.error("❌ Copy failed")
        
        with st.expander("📜 **Check Stored Data Script**"):
            st.code(stored_check_script, language="javascript")
        
        # Manual Report ID verification
        st.write("**🎯 Manual Verification:**")
        manual_report_id = st.text_input("Enter Report ID", placeholder="file_1728123456789")
        
        if manual_report_id:
            manual_script = f"""
// 🎯 Manual Verification with Report ID: {manual_report_id}
const web3 = new Web3('https://sepolia.gateway.tenderly.co');
const contractABI = [{{
    "inputs": [
        {{"internalType": "string", "name": "reportId", "type": "string"}},
        {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
    ],
    "name": "verifyIntegrity",
    "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
    "stateMutability": "view",
    "type": "function"
}}];

const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
contract.methods.verifyIntegrity('{manual_report_id}', '{verify_hash}').call()
    .then(result => {{
        if (result) {{
            console.log('%c✅ MANUAL VERIFICATION SUCCESSFUL!', 'color: green; font-size: 16px;');
        }} else {{
            console.log('%c❌ MANUAL VERIFICATION FAILED!', 'color: red; font-size: 16px;');
        }}
    }})
    .catch(error => console.error('❌ Error:', error));
"""
            
            if st.button("🎯 **Copy Manual Script**"):
                try:
                    pyperclip.copy(manual_script)
                    st.success("✅ **Manual script copied!**")
                except:
                    st.error("❌ Copy failed")
            
            with st.expander("📜 **Manual Verification Script**"):
                st.code(manual_script, language="javascript")
    
# Hash Search Section - WORKING
if search_hash:
    st.divider()
    st.subheader(f"🔍 **Hash Search: `{search_hash[:20]}...`**")
    
    # Generate search script
    hash_search_script = f"""
// 🔍 WORKING Hash Search Script
// Searching for: {search_hash}

console.log("🔍 Searching for hash: {search_hash}");

if (typeof Web3 === 'undefined') {{
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{ searchHash(); }};
    document.head.appendChild(script);
}} else {{
    searchHash();
}}

async function searchHash() {{
    try {{
        const web3 = new Web3('https://sepolia.gateway.tenderly.co');
        console.log("✅ Connected to Sepolia");
        
        // Method 1: Check localStorage
        const stored = localStorage.getItem('anchor_{search_hash}');
        if (stored) {{
            const data = JSON.parse(stored);
            console.log("✅ FOUND in localStorage!");
            console.log("📋 Report ID:", data.reportId);
            console.log("📄 File:", data.fileName);
            console.log("🔗 Transaction:", data.txHash);
            
            // Verify on blockchain
            const contractABI = [{{
                "inputs": [
                    {{"internalType": "string", "name": "reportId", "type": "string"}},
                    {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
                ],
                "name": "verifyIntegrity",
                "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
                "stateMutability": "view",
                "type": "function"
            }}];
            
            const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
            const result = await contract.methods.verifyIntegrity(data.reportId, '{search_hash}').call();
            
            if (result) {{
                console.log("%c🎉 BLOCKCHAIN VERIFICATION SUCCESSFUL! 🎉", "color: green; font-size: 18px; font-weight: bold;");
            }} else {{
                console.log("%c⚠️ BLOCKCHAIN VERIFICATION FAILED", "color: orange; font-size: 16px;");
            }}
        }} else {{
            console.log("⚠️ Hash not found in localStorage");
            console.log("💡 Try checking with the exact Report ID if you have it");
            
            // Get blockchain stats
            const contractABI = [{{
                "inputs": [],
                "name": "getTotalRecords",
                "outputs": [{{"internalType": "uint256", "name": "", "type": "uint256"}}],
                "stateMutability": "view",
                "type": "function"
            }}];
            
            const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
            const total = await contract.methods.getTotalRecords().call();
            console.log("📊 Total records on blockchain:", total.toString());
            console.log("🔍 Hash might be on blockchain but not in localStorage");
        }}
    }} catch (error) {{
        console.error("❌ Search error:", error);
    }}
}}
"""
    
    col_search1, col_search2 = st.columns([1, 1])
    
    with col_search1:
        if st.button("🔍 **Copy Hash Search Script**", type="primary", key="hash_search_btn"):
            try:
                pyperclip.copy(hash_search_script)
                st.success("✅ **Hash search script copied!**")
                st.balloons()
                st.info("📋 Paste in browser console to search")
            except:
                st.error("❌ Copy failed")
        
        with st.expander("📜 **Hash Search Script**", expanded=True):
            st.code(hash_search_script, language="javascript")
    
    with col_search2:
        st.info("**🎯 Manual Search with Report ID:**")
        search_report_id = st.text_input("Report ID for this hash", placeholder="file_1728123456789", key="search_manual_id")
        
        if search_report_id:
            manual_hash_script = f"""
// 🎯 Manual Hash Search with Report ID
const web3 = new Web3('https://sepolia.gateway.tenderly.co');
const contractABI = [{{
    "inputs": [
        {{"internalType": "string", "name": "reportId", "type": "string"}},
        {{"internalType": "string", "name": "fileHashSha256", "type": "string"}}
    ],
    "name": "verifyIntegrity",
    "outputs": [{{"internalType": "bool", "name": "", "type": "bool"}}],
    "stateMutability": "view",
    "type": "function"
}}];

console.log("🎯 Manual verification:");
console.log("Report ID: {search_report_id}");
console.log("Hash: {search_hash}");

const contract = new web3.eth.Contract(contractABI, '0x950fb7b4718f24b10263585accb987bbe724e867');
contract.methods.verifyIntegrity('{search_report_id}', '{search_hash}').call()
    .then(result => {{
        if (result) {{
            console.log('%c✅ HASH FOUND ON BLOCKCHAIN!', 'color: green; font-size: 16px; font-weight: bold;');
        }} else {{
            console.log('%c❌ HASH NOT FOUND!', 'color: red; font-size: 16px;');
        }}
    }})
    .catch(error => console.error('❌ Error:', error));
"""
            
            if st.button("🎯 **Copy Manual Hash Search**", key="manual_hash_search"):
                try:
                    pyperclip.copy(manual_hash_script)
                    st.success("✅ **Manual search script copied!**")
                except:
                    st.error("❌ Copy failed")
            
            with st.expander("📜 **Manual Hash Search Script**"):
                st.code(manual_hash_script, language="javascript")
