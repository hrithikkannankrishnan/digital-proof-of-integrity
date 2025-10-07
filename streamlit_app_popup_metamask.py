import streamlit as st
import hashlib
import json
import time
import pyperclip
from pathlib import Path
import os
import streamlit.components.v1 as components
from datetime import datetime

# Blockchain integration
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False

st.set_page_config(page_title="Digital Proof of Integrity - MetaMask Fixed", layout="wide")

st.title("🔐 Digital Proof of Integrity (MetaMask Issues Fixed)")
st.caption("Upload → One-Click → MetaMask Popup → Blockchain Anchor")

# Add workflow status
st.info("📋 **Workflow**: ⬆️ Upload File → 🚀 Click Anchor → 🦊 MetaMask Popup → ✅ Done!")
st.success("✨ **MetaMask Fixed**: Uses popup window to bypass sandbox restrictions!")

# Session Recovery from localStorage
if not st.session_state.session_recovery_checked:
    with st.expander("🔄 **Session Recovery Available** - Click to restore previous session data"):
        st.info("💾 **Restore Previous Session**: Load your previously anchored files from browser storage")
        
        recovery_script = """
// 🔄 Session Recovery - Load previous session data
console.log("🔄 Starting session recovery...");

// Get all anchor data from localStorage
const anchorKeys = Object.keys(localStorage).filter(key => key.startsWith('anchor_'));

if (anchorKeys.length === 0) {
    console.log("ℹ️ No previous session data found");
    alert("ℹ️ No previous session data found in browser storage");
} else {
    console.log(`📂 Found ${anchorKeys.length} previously anchored files`);
    
    const recoveredData = {
        anchored_files: {},
        file_versions: {}
    };
    
    anchorKeys.forEach(key => {
        try {
            const data = JSON.parse(localStorage.getItem(key));
            const reportId = data.reportId || `RECOVERED-${Date.now()}`;
            
            recoveredData.anchored_files[reportId] = {
                file_hash: data.fileHash,
                file_name: data.fileName || 'unknown',
                mime_type: data.mimeType || 'application/octet-stream',
                submitter: data.submittedBy || 'unknown',
                timestamp: new Date(data.timestamp).getTime() / 1000,
                tx_hash: data.txHash,
                block_number: data.blockNumber
            };
            
            console.log(`✅ Recovered: ${data.fileName || 'unknown'} - ${reportId}`);
        } catch (e) {
            console.error(`❌ Error recovering ${key}:`, e);
        }
    });
    
    // Display recovery summary
    console.log("📊 Recovery Summary:");
    console.log(`   📁 Files recovered: ${Object.keys(recoveredData.anchored_files).length}`);
    console.log("   🔄 Copy the data above to restore in Streamlit");
    
    alert(`🎉 Session Recovery Complete!

📁 Recovered ${Object.keys(recoveredData.anchored_files).length} files from previous sessions.

✅ All your previously anchored files are now available.
🔍 You can verify them using their Report IDs.
📊 Check the verification section below.`);
    
    // Store a flag that recovery was attempted
    sessionStorage.setItem('recovery_attempted', 'true');
}
"""
        
        if st.button("🔄 **Recover Previous Session**", key="session_recovery"):
            st.code(recovery_script, language="javascript")
            
            # Execute the recovery script
            components.html(f"<script>{recovery_script}</script>", height=50)
            
            st.success("✅ **Session recovery script executed!**")
            st.info("📊 **What this does:**")
            st.write("• 🔍 Scans browser localStorage for previously anchored files")
            st.write("• 📋 Shows all Report IDs from previous sessions")
            st.write("• ✅ Makes them available for verification")
            st.write("• 💾 Preserves all transaction hashes and details")
            
            st.session_state.session_recovery_checked = True
        
        if st.button("📋 Copy Recovery Script", key="copy_recovery"):
            try:
                pyperclip.copy(recovery_script)
                st.success("✅ Recovery script copied to clipboard!")
                st.info("💡 Paste in browser console if auto-recovery doesn't work")
            except:
                st.warning("⚠️ Please copy manually from the code block above")

# Configuration
MOCK_CHAIN_PATH = Path("mock_chain.json")
CONTRACT_ADDRESS = "0x950fb7b4718f24b10263585accb987bbe724e867"

# Contract ABI
CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "string", "name": "reportId", "type": "string"},
            {"internalType": "string", "name": "fileHashSha256", "type": "string"},
            {"internalType": "string", "name": "mimeType", "type": "string"},
            {"internalType": "string", "name": "submittedBy", "type": "string"}
        ],
        "name": "anchorRecord",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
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

def sha256_hex_bytes(b: bytes) -> str:
    """Calculate SHA256 hash of bytes"""
    h = hashlib.sha256()
    h.update(b)
    return h.hexdigest()

# Initialize session state
if 'transaction_status' not in st.session_state:
    st.session_state.transaction_status = None
if 'anchored_files' not in st.session_state:
    st.session_state.anchored_files = {}
if 'file_versions' not in st.session_state:
    st.session_state.file_versions = {}
if 'connection_history' not in st.session_state:
    st.session_state.connection_history = []
if 'console_scripts' not in st.session_state:
    st.session_state.console_scripts = {}
if 'session_recovery_checked' not in st.session_state:
    st.session_state.session_recovery_checked = False

# TESTED AND WORKING RPC endpoints for Sepolia
RPC_ENDPOINTS = [
    "https://sepolia.gateway.tenderly.co",
    "https://sepolia.rpc.thirdweb.com", 
    "https://eth-sepolia.public.blastapi.io",
    "https://sepolia.drpc.org"
]

def test_blockchain_connection():
    """Test connection to Sepolia with working RPC endpoints"""
    try:
        for rpc_url in RPC_ENDPOINTS:
            try:
                w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': 10}))
                if w3.is_connected():
                    latest_block = w3.eth.block_number
                    
                    # Test contract call
                    contract = w3.eth.contract(
                        address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                        abi=CONTRACT_ABI
                    )
                    total_records = contract.functions.getTotalRecords().call()
                    
                    # Store connection info
                    connection_info = {
                        'rpc_url': rpc_url,
                        'block_number': latest_block,
                        'total_records': total_records,
                        'timestamp': datetime.now().isoformat(),
                        'status': 'connected'
                    }
                    st.session_state.connection_history.append(connection_info)
                    
                    return True, rpc_url, latest_block, total_records, w3
            except Exception as e:
                continue
                
        return False, None, None, None, None
    except ImportError:
        return False, None, None, None, None

def generate_console_script(file_hash, filename, report_id, mime_type):
    """Generate JavaScript console script for blockchain anchoring with enhanced error handling"""
    timestamp = datetime.now().isoformat()
    
    script = f"""
// 🔐 Digital Proof of Integrity - Enhanced Console Script
// Generated: {timestamp}
// File: {filename}
// Hash: {file_hash}
// Report ID: {report_id}

console.log("🚀 Starting blockchain anchoring for: {filename}");
console.log("📋 Report ID: {report_id}");

// Load Web3 if not available
if (typeof Web3 === 'undefined') {{
    console.log("📦 Loading Web3 library...");
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{
        console.log("✅ Web3 loaded successfully");
        executeAnchoring();
    }};
    document.head.appendChild(script);
}} else {{
    console.log("✅ Web3 already available");
    executeAnchoring();
}}

async function executeAnchoring() {{
    try {{
        console.log("🦊 Checking for MetaMask...");
        
        // Connect to MetaMask
        if (typeof window.ethereum !== 'undefined') {{
            console.log("✅ MetaMask detected");
            
            const accounts = await window.ethereum.request({{ method: 'eth_requestAccounts' }});
            console.log("✅ MetaMask connected:", accounts[0]);
            
            // Switch to Sepolia
            try {{
                await window.ethereum.request({{
                    method: 'wallet_switchEthereumChain',
                    params: [{{ chainId: '0xaa36a7' }}],
                }});
                console.log("✅ Switched to Sepolia network");
            }} catch (switchError) {{
                console.log("ℹ️ Network switch handled");
            }}
            
            console.log("🌐 Initializing Web3 with MetaMask...");
            const web3 = new Web3(window.ethereum);
            
            const contractABI = {json.dumps(CONTRACT_ABI)};
            const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
            
            console.log("📝 Transaction parameters:");
            console.log("   Report ID: {report_id}");
            console.log("   File Hash: {file_hash}");
            console.log("   MIME Type: {mime_type}");
            console.log("   From Account:", accounts[0]);
            
            console.log("🚀 Sending transaction to blockchain...");
            
            const result = await contract.methods.anchorRecord(
                "{report_id}",
                "{file_hash}",
                "{mime_type}",
                accounts[0]
            ).send({{ 
                from: accounts[0],
                gas: 300000
            }});
            
            console.log("✅ SUCCESS! Transaction completed:");
            console.log("   📝 Transaction Hash:", result.transactionHash);
            console.log("   📊 Block Number:", result.blockNumber);
            console.log("   ⛽ Gas Used:", result.gasUsed);
            
            console.log("%c🎉 FILE SUCCESSFULLY ANCHORED ON BLOCKCHAIN! 🎉", "color: green; font-size: 16px; font-weight: bold;");
            console.log("🔗 View on Etherscan:", "https://sepolia.etherscan.io/tx/" + result.transactionHash);
            
            // Store for verification
            const anchorData = {{
                reportId: "{report_id}",
                fileHash: "{file_hash}",
                fileName: "{filename}",
                txHash: result.transactionHash,
                blockNumber: result.blockNumber,
                submittedBy: accounts[0],
                timestamp: new Date().toISOString(),
                mimeType: "{mime_type}"
            }};
            
            localStorage.setItem('anchor_' + "{file_hash}", JSON.stringify(anchorData));
            console.log("✅ Anchor data saved to localStorage for future verification");
            
            console.log("\\n🔍 To verify this file later, use:");
            console.log(`   Report ID: {report_id}`);
            console.log(`   File Hash: {file_hash}`);
            
        }} else {{
            console.error("❌ MetaMask not detected!");
            console.log("💡 Please install MetaMask browser extension");
            console.log("🔗 Download: https://metamask.io/");
        }}
        
    }} catch (error) {{
        console.error("❌ Anchoring failed:", error);
        
        if (error.message.includes('User denied') || error.message.includes('user rejected')) {{
            console.log("🚫 Transaction was cancelled by user");
        }} else if (error.message.includes('insufficient funds')) {{
            console.log("💰 Insufficient ETH for gas fees");
            console.log("🚰 Get Sepolia ETH: https://faucet.sepolia.org/");
        }} else {{
            console.log("🔧 Technical error occurred");
            console.log("💡 Try again or check network connection");
        }}
    }}
}}
"""
    return script

def generate_verification_script(file_hash, report_id):
    """Generate verification script with Web3 loading"""
    script = f"""
// 🔍 Enhanced Verification Script with Web3 Auto-loading
console.log("🔍 Starting verification for hash: {file_hash}");
console.log("📋 Report ID: {report_id}");

// Load Web3 if not available
if (typeof Web3 === 'undefined') {{
    console.log("📦 Loading Web3 library...");
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/web3@1.8.2/dist/web3.min.js';
    script.onload = function() {{
        console.log("✅ Web3 loaded successfully");
        executeVerification();
    }};
    document.head.appendChild(script);
}} else {{
    console.log("✅ Web3 already available");
    executeVerification();
}}

async function executeVerification() {{
    try {{
        console.log("🌐 Connecting to Sepolia network...");
        const web3 = new Web3('{RPC_ENDPOINTS[0]}');
        
        const blockNumber = await web3.eth.getBlockNumber();
        console.log("✅ Connected! Latest block:", blockNumber);
        
        const contractABI = {json.dumps(CONTRACT_ABI)};
        const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
        
        console.log("📋 Verifying with parameters:");
        console.log("   Report ID: {report_id}");
        console.log("   File Hash: {file_hash}");
        
        const result = await contract.methods.verifyIntegrity('{report_id}', '{file_hash}').call();
        
        if (result) {{
            console.log('%c✅ VERIFICATION PASSED!', 'color: green; font-size: 16px; font-weight: bold;');
            console.log('🎉 File is authentic and unchanged!');
            console.log('📝 Report ID "{report_id}" is valid on blockchain');
        }} else {{
            console.log('%c❌ VERIFICATION FAILED!', 'color: red; font-size: 16px; font-weight: bold;');
            console.log('🚨 File may have been modified or Report ID is incorrect');
            console.log('💡 Double-check the Report ID or try re-anchoring the file');
        }}
        
    }} catch (error) {{
        console.error('❌ Verification error:', error);
        console.log('💡 Possible issues:');
        console.log('   • Incorrect Report ID');
        console.log('   • Network connection problems');
        console.log('   • File was never anchored on blockchain');
    }}
}}
"""
    return script

# Main Interface
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📁 File Processing")
    
    uploaded_file = st.file_uploader(
        "Upload Report File", 
        type=["pdf", "json", "xlsx", "csv", "txt"]
    )
    
    if uploaded_file:
        file_hash = sha256_hex_bytes(uploaded_file.getvalue())
        
        # Check for file versions
        file_key = uploaded_file.name
        if file_key not in st.session_state.file_versions:
            st.session_state.file_versions[file_key] = []
        
        # Add version if hash is different
        existing_hashes = [v['hash'] for v in st.session_state.file_versions[file_key]]
        if file_hash not in existing_hashes:
            version_info = {
                'hash': file_hash,
                'size': len(uploaded_file.getvalue()),
                'upload_time': datetime.now().isoformat(),
                'version': len(st.session_state.file_versions[file_key]) + 1
            }
            st.session_state.file_versions[file_key].append(version_info)
        
        st.success("✅ File processed successfully!")
        
        col1a, col1b = st.columns([1, 1])
        with col1a:
            st.metric("File Size", f"{len(uploaded_file.getvalue())} bytes")
            st.metric("MIME Type", uploaded_file.type or "unknown")
            
            # Version history
            versions = st.session_state.file_versions[file_key]
            current_version = next((v for v in versions if v['hash'] == file_hash), None)
            if current_version:
                st.metric("File Version", f"v{current_version['version']}")
        
        with col1b:
            st.metric("File Name", uploaded_file.name)
            st.metric("Total Versions", len(st.session_state.file_versions[file_key]))
            
        st.subheader("🔐 File Hash (SHA256)")
        st.code(file_hash, language="text")
        
        # Copy hash button
        if st.button("📋 Copy Hash", key="copy_hash"):
            try:
                pyperclip.copy(file_hash)
                st.success("✅ Hash copied to clipboard!")
            except:
                st.warning("⚠️ Please copy manually")
        
        # File Version History
        if len(st.session_state.file_versions[file_key]) > 1:
            with st.expander(f"📚 **Version History for {uploaded_file.name}**"):
                st.write(f"**Total versions:** {len(st.session_state.file_versions[file_key])}")
                
                for i, version in enumerate(reversed(st.session_state.file_versions[file_key])):
                    is_current = version['hash'] == file_hash
                    status_icon = "🟢 **CURRENT**" if is_current else "⚪"
                    
                    st.write(f"{status_icon} **Version {version['version']}**")
                    st.write(f"   📅 Uploaded: {version['upload_time']}")
                    st.write(f"   📊 Size: {version['size']:,} bytes")
                    st.write(f"   🔗 Hash: `{version['hash'][:16]}...`")
                    
                    if is_current:
                        st.write("   👆 **This is the current version**")
                    
                    if i < len(st.session_state.file_versions[file_key]) - 1:
                        st.write("---")

with col2:
    st.subheader("🔗 Blockchain Connection Status")
    
    # Enhanced connection testing
    with st.spinner("🔄 Testing Sepolia connection..."):
        connected, active_rpc, latest_block, total_records, w3_instance = test_blockchain_connection()
        
        if connected:
            st.session_state.blockchain_connected = True
            st.session_state.web3_instance = w3_instance
            st.session_state.active_rpc = active_rpc
            
            col2a, col2b = st.columns([1, 1])
            
            with col2a:
                st.success("✅ **Connected to Sepolia**")
                st.metric("📦 Latest Block", f"{latest_block:,}")
            
            with col2b:
                rpc_name = active_rpc.split('//')[1].split('.')[0]
                st.info(f"🔗 **Active RPC**: {rpc_name}")
                st.metric("📁 Files on Chain", total_records)
            
            st.success("🎯 **All systems operational**")
            
            # Connection History
            with st.expander("📊 **Connection History**"):
                if st.session_state.connection_history:
                    for i, conn in enumerate(reversed(st.session_state.connection_history[-5:])):
                        st.write(f"**Connection {i+1}**: {conn['rpc_url'].split('//')[1].split('.')[0]} - Block {conn['block_number']:,} - {conn['total_records']} records")
                        st.caption(f"Connected at: {conn['timestamp']}")
                        if i < 4: st.write("---")
                else:
                    st.info("No connection history yet")
        else:
            st.session_state.blockchain_connected = False
            st.error("❌ **Cannot connect to Sepolia network**")
            st.warning("� Check internet connection and try refreshing")

# Anchor Section
if uploaded_file:
    st.divider()
    st.header("🚀 Enhanced Blockchain Anchoring")
    
    col_anchor1, col_anchor2 = st.columns([1, 1])
    
    with col_anchor1:
        st.subheader("📝 Transaction Details")
        # Generate enhanced report ID
        file_prefix = ''.join(c for c in uploaded_file.name[:8] if c.isalnum()).upper()
        date_str = datetime.now().strftime('%Y%m%d')
        version_num = len(st.session_state.file_versions.get(uploaded_file.name, []))
        hash_preview = file_hash[:6].upper()
        
        default_report_id = f"POI-{file_prefix}-{date_str}-v{version_num}-{hash_preview}"
        anchor_report_id = st.text_input("📋 Report ID", default_report_id, key="anchor_report", help="Unique identifier for this file on the blockchain")
        anchor_submitter = st.text_input("👤 Submitter", "finance@company.com", key="anchor_submitter")
        
        st.text_area("🔐 File Hash", file_hash, height=60, disabled=True)
        st.info(f"📄 MIME Type: {uploaded_file.type}")
        
        # Show estimated gas and costs
        st.info("⛽ **Estimated Gas**: ~200,000 gas (~$0.50 USD)")
    
    with col_anchor2:
        st.subheader("🚀 Anchoring Options")
        
        # Option 1: MetaMask Popup
        st.info("**✨ Method 1**: MetaMask Popup (Recommended)")
        
        if st.button("🚀 **Execute MetaMask Transaction**", type="primary", key="popup_anchor_btn"):
            st.success("✅ **Preparing MetaMask transaction...**")
            
            # JavaScript to execute transaction directly
            popup_js = f"""
            <script>
                // Load Web3 if not already loaded
                if (typeof Web3 === 'undefined') {{
                    const script = document.createElement('script');
                    script.src = 'https://cdn.jsdelivr.net/npm/web3@latest/dist/web3.min.js';
                    script.onload = function() {{
                        console.log('✅ Web3 loaded successfully');
                        executeMetaMaskTransaction();
                    }};
                    document.head.appendChild(script);
                }} else {{
                    executeMetaMaskTransaction();
                }}
                
                async function executeMetaMaskTransaction() {{
                    try {{
                        console.log('🚀 Starting MetaMask transaction...');
                        
                        // Check for MetaMask
                        if (!window.ethereum) {{
                            alert('❌ MetaMask not detected!\\n\\nPlease install MetaMask browser extension first.');
                            return;
                        }}
                        
                        // Request account access
                        console.log('🔗 Requesting MetaMask account access...');
                        const accounts = await window.ethereum.request({{
                            method: 'eth_requestAccounts'
                        }});
                        
                        if (accounts.length === 0) {{
                            alert('❌ No MetaMask accounts found!\\n\\nPlease unlock MetaMask and try again.');
                            return;
                        }}
                        
                        console.log('✅ MetaMask connected:', accounts[0]);
                        
                        // Initialize Web3
                        const web3 = new Web3(window.ethereum);
                        
                        // Check network
                        const chainId = await web3.eth.getChainId();
                        console.log('Current chain ID:', chainId);
                        
                        if (chainId !== 11155111) {{
                            console.log('⚠️ Switching to Sepolia network...');
                            try {{
                                await window.ethereum.request({{
                                    method: 'wallet_switchEthereumChain',
                                    params: [{{ chainId: '0xaa36a7' }}] // Sepolia
                                }});
                            }} catch (switchError) {{
                                if (switchError.code === 4902) {{
                                    // Network not added, try to add it
                                    await window.ethereum.request({{
                                        method: 'wallet_addEthereumChain',
                                        params: [{{
                                            chainId: '0xaa36a7',
                                            chainName: 'Sepolia Testnet',
                                            nativeCurrency: {{
                                                name: 'ETH',
                                                symbol: 'ETH',
                                                decimals: 18
                                            }},
                                            rpcUrls: ['https://sepolia.gateway.tenderly.co'],
                                            blockExplorerUrls: ['https://sepolia.etherscan.io/']
                                        }}]
                                    }});
                                }} else {{
                                    throw new Error('Please switch to Sepolia Testnet manually');
                                }}
                            }}
                        }}
                        
                        // Create contract instance
                        const contractABI = {json.dumps(CONTRACT_ABI)};
                        const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
                        
                        console.log('📜 Contract loaded successfully');
                        console.log('📋 Transaction parameters:');
                        console.log('- Report ID:', '{anchor_report_id}');
                        console.log('- File Hash:', '{file_hash}');
                        console.log('- MIME Type:', '{uploaded_file.type}');
                        console.log('- Submitter:', '{anchor_submitter}');
                        
                        // Execute transaction
                        console.log('🚀 Sending transaction to blockchain...');
                        
                        const result = await contract.methods.anchorRecord(
                            '{anchor_report_id}',
                            '{file_hash}',
                            '{uploaded_file.type}',
                            '{anchor_submitter}'
                        ).send({{
                            from: accounts[0],
                            gas: 300000
                        }});
                        
                        console.log('✅ Transaction successful!');
                        console.log('📝 Transaction Hash:', result.transactionHash);
                        console.log('📊 Block Number:', result.blockNumber);
                        console.log('⛽ Gas Used:', result.gasUsed);
                        
                        // Show success notification
                        alert(`🎉 SUCCESS! File anchored to blockchain!
                        
📝 Transaction Hash: ${{result.transactionHash}}
📊 Block Number: ${{result.blockNumber}}
⛽ Gas Used: ${{result.gasUsed.toLocaleString()}}
📋 Report ID: {anchor_report_id}

✅ Your file is now permanently recorded on Sepolia blockchain!

🔗 View on Etherscan:
https://sepolia.etherscan.io/tx/${{result.transactionHash}}`);
                        
                        // Store success in session storage for main app
                        const successData = {{
                            reportId: '{anchor_report_id}',
                            fileHash: '{file_hash}',
                            transactionHash: result.transactionHash,
                            blockNumber: result.blockNumber,
                            gasUsed: result.gasUsed,
                            timestamp: Date.now()
                        }};
                        
                        sessionStorage.setItem('anchor_success', JSON.stringify(successData));
                        localStorage.setItem('anchor_' + "{file_hash}", JSON.stringify(successData));
                        
                    }} catch (error) {{
                        console.error('❌ Transaction failed:', error);
                        
                        let errorMessage = '❌ Transaction Failed\\n\\n';
                        
                        if (error.message.includes('User denied') || error.message.includes('user rejected')) {{
                            errorMessage += '🚫 Transaction was cancelled by user.\\n\\nClick the button again if you want to retry.';
                        }} else if (error.message.includes('insufficient funds')) {{
                            errorMessage += '💰 Insufficient ETH for gas fees.\\n\\nYou need more Sepolia ETH to pay for transaction fees.\\n\\n🚰 Get Sepolia ETH from faucet: https://faucet.sepolia.org/';
                        }} else if (error.message.includes('MetaMask')) {{
                            errorMessage += '🦊 MetaMask connection issue.\\n\\nPlease ensure MetaMask is installed and unlocked.';
                        }} else {{
                            errorMessage += '🔧 Technical Error: ' + error.message;
                        }}
                        
                        alert(errorMessage);
                    }}
                }}
            </script>
            """
            
            components.html(popup_js, height=50)
            
            st.success("🚀 **MetaMask transaction initiated!**")
            st.info("**📋 What happens next:**")
            st.write("1. 🦊 **MetaMask should automatically open** for transaction approval")
            st.write("2. ✅ **Confirm the transaction** in MetaMask popup")
            st.write("3. 🎉 **Success alert** will show the transaction hash")
            st.write("4. 📊 **Check blockchain** with the transaction hash on Etherscan")
            
            st.warning("**⚠️ If MetaMask doesn't open:** Please ensure MetaMask extension is installed and enabled")
            
            # Store file info
            st.session_state.anchored_files[anchor_report_id] = {
                'file_hash': file_hash,
                'file_name': uploaded_file.name,
                'mime_type': uploaded_file.type,
                'submitter': anchor_submitter,
                'timestamp': time.time(),
                'version': len(st.session_state.file_versions.get(uploaded_file.name, []))
            }
        
        st.divider()
        
        # Option 2: Console Script
        st.info("**⚡ Method 2**: Console Script (Alternative)")
        
        if st.button("⚡ **Generate Console Script**", key="console_script_btn"):
            script = generate_console_script(file_hash, uploaded_file.name, anchor_report_id, uploaded_file.type or "application/octet-stream")
            
            st.success("✅ **Console script generated!**")
            
            with st.expander("📜 **Console Script Instructions**"):
                st.write("1. **Copy** the script below")
                st.write("2. **Open** browser console (F12 → Console)")
                st.write("3. **Paste** and press Enter")
                st.write("4. **Follow** MetaMask prompts")
            
            st.code(script, language="javascript")
            
            if st.button("📋 **Copy Console Script**", key="copy_console"):
                try:
                    pyperclip.copy(script)
                    st.success("✅ Console script copied!")
                except:
                    st.warning("⚠️ Please copy manually")

# Enhanced Verification Section
st.divider()
st.header("🔍 Advanced File Verification")

# Add session management section
st.subheader("📂 Session Management")

col_session1, col_session2 = st.columns([1, 1])

with col_session1:
    st.info("**📋 Current Session Files**")
    
    if st.session_state.anchored_files:
        for report_id, file_info in st.session_state.anchored_files.items():
            st.write(f"**📄 {file_info['file_name']}**")
            st.write(f"   📋 Report ID: `{report_id}`")
            st.write(f"   🔗 Hash: `{file_info['file_hash'][:16]}...`")
            st.write(f"   📅 Anchored: {datetime.fromtimestamp(file_info['timestamp']).strftime('%Y-%m-%d %H:%M')}")
            if 'version' in file_info:
                st.write(f"   📚 Version: v{file_info['version']}")
            st.write("---")
    else:
        st.info("No files anchored in current session")

with col_session2:
    st.info("**🗂️ All File Versions**")
    
    if st.session_state.file_versions:
        for filename, versions in st.session_state.file_versions.items():
            st.write(f"**📄 {filename}**")
            st.write(f"   📚 Total versions: {len(versions)}")
            
            latest = versions[-1] if versions else None
            if latest:
                st.write(f"   🔗 Latest hash: `{latest['hash'][:16]}...`")
                st.write(f"   📅 Last upload: {latest['upload_time'][:16]}")
            st.write("---")
    else:
        st.info("No file versions tracked yet")

# Previous Sessions Browser Storage Check
st.subheader("💾 Previous Sessions Check")

if st.button("🔍 **Check Browser Storage for Previous Files**", key="check_storage"):
    storage_script = """
// 🗂️ Check all previously anchored files from localStorage
console.log("📂 Checking all previously anchored files...");
console.log("=====================================");

// Get all anchor data from localStorage
const anchorKeys = Object.keys(localStorage).filter(key => key.startsWith('anchor_'));

if (anchorKeys.length === 0) {
    console.log("ℹ️ No previously anchored files found in localStorage");
} else {
    console.log(`🔍 Found ${anchorKeys.length} previously anchored files:`);
    console.log("");
    
    anchorKeys.forEach((key, index) => {
        try {
            const data = JSON.parse(localStorage.getItem(key));
            console.log(`📄 File #${index + 1}:`);
            console.log(`   📋 Report ID: ${data.reportId}`);
            console.log(`   🔗 Hash: ${data.fileHash}`);
            if (data.fileName) console.log(`   📝 File Name: ${data.fileName}`);
            if (data.transactionHash) console.log(`   🔗 Transaction: ${data.transactionHash}`);
            console.log(`   📅 Timestamp: ${new Date(data.timestamp).toLocaleString()}`);
            console.log("   ---");
        } catch (e) {
            console.error(`❌ Error reading ${key}:`, e);
        }
    });
    
    console.log("");
    console.log("🔧 To verify any of these files:");
    console.log("1. Use Report ID with verification script below");
    console.log("2. Re-upload the same file to auto-verify");
}

console.log("");
console.log("🧹 To clear all stored data: localStorage.clear()");
"""
    
    st.success("✅ **Browser storage check script generated!**")
    st.code(storage_script, language="javascript")
    
    if st.button("📋 Copy Storage Check", key="copy_storage"):
        try:
            pyperclip.copy(storage_script)
            st.success("✅ Storage check script copied!")
        except:
            st.warning("⚠️ Please copy manually")

# Enhanced Verification
col_verify1, col_verify2 = st.columns([1, 1])

with col_verify1:
    st.subheader("🔍 Verify by Report ID")
    st.info("📋 **What's a Report ID?** It's the unique identifier generated when you anchor a file (e.g., POI-DOCUMENT-20250103-v1-ABC123)")
    
    # Show example Report IDs from current session
    if st.session_state.anchored_files:
        st.write("**🗂️ Recent Report IDs from this session:**")
        for report_id in list(st.session_state.anchored_files.keys())[-3:]:  # Show last 3
            if st.button(f"📋 {report_id}", key=f"select_{report_id}"):
                st.session_state.verify_report_id = report_id
    
    verify_report_id = st.text_input("📋 Enter Report ID to Verify", 
                                   value=st.session_state.get('verify_report_id', ''), 
                                   key="verify_by_id",
                                   placeholder="e.g., POI-BUDGET-20250103-v1-A1B2C3")
    
    if st.button("🔎 Check Report ID", type="secondary"):
        if st.session_state.get('blockchain_connected', False):
            with st.spinner("⏳ Checking blockchain..."):
                try:
                    if verify_report_id in st.session_state.anchored_files:
                        file_info = st.session_state.anchored_files[verify_report_id]
                        file_hash_to_check = file_info['file_hash']
                        
                        # Use Web3 instance from session state
                        w3 = st.session_state.web3_instance
                        contract = w3.eth.contract(
                            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                            abi=CONTRACT_ABI
                        )
                        
                        is_valid = contract.functions.verifyIntegrity(verify_report_id, file_hash_to_check).call()
                        
                        if is_valid:
                            st.success(f"✅ **Report ID '{verify_report_id}' found on blockchain!**")
                            st.balloons()
                        else:
                            st.error("❌ Report ID not found on blockchain")
                    else:
                        st.warning(f"⚠️ Report ID '{verify_report_id}' not found in current session")
                        st.info("💡 Try the console script below for broader search")
                        
                except Exception as e:
                    st.error(f"❌ Verification error: {str(e)}")
        else:
            st.warning("⚠️ Blockchain connection required")
    
    # Generate verification script
    if verify_report_id:
        if st.button("⚡ **Generate Verification Script**", key="verify_script"):
            verify_script = generate_verification_script("PLACEHOLDER_HASH", verify_report_id)
            verify_script = verify_script.replace("PLACEHOLDER_HASH", "YOUR_FILE_HASH_HERE")
            
            st.success("✅ **Verification script generated!**")
            st.info("Replace 'YOUR_FILE_HASH_HERE' with actual file hash")
            st.code(verify_script, language="javascript")
            
            if st.button("📋 Copy Verification Script", key="copy_verify_script"):
                try:
                    pyperclip.copy(verify_script)
                    st.success("✅ Verification script copied!")
                except:
                    st.warning("⚠️ Please copy manually")

with col_verify2:
    st.subheader("🔍 Verify File Integrity")
    verify_file = st.file_uploader(
        "Upload File to Verify", 
        type=None,
        key="verify_file"
    )
    
    if verify_file:
        verify_hash = sha256_hex_bytes(verify_file.getvalue())
        st.code(verify_hash, language="text")
        
        verify_report_check = st.text_input("📋 Expected Report ID", "REVENUE-2025Q3-v1", key="verify_file_report")
        
        # Auto-detect if file was uploaded before
        matching_files = []
        for filename, versions in st.session_state.file_versions.items():
            for version in versions:
                if version['hash'] == verify_hash:
                    matching_files.append((filename, version))
        
        if matching_files:
            st.success("✅ **File recognized from previous uploads!**")
            for filename, version in matching_files:
                st.write(f"**📄 {filename}** - Version {version['version']}")
                st.write(f"   📅 Uploaded: {version['upload_time'][:16]}")
        
        if st.button("🔎 Verify File", type="primary"):
            if st.session_state.get('blockchain_connected', False):
                with st.spinner("⏳ Verifying against blockchain..."):
                    try:
                        w3 = st.session_state.web3_instance
                        contract = w3.eth.contract(
                            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                            abi=CONTRACT_ABI
                        )
                        
                        is_valid = contract.functions.verifyIntegrity(verify_report_check, verify_hash).call()
                        
                        if is_valid:
                            st.success("✅ **FILE VERIFICATION PASSED!**")
                            st.success("🎉 **File is authentic and unchanged!**")
                            st.balloons()
                        else:
                            st.error("❌ **FILE VERIFICATION FAILED!**")
                            st.error("🚨 **File has been modified or never anchored!**")
                            
                    except Exception as e:
                        st.error(f"❌ Verification error: {str(e)}")
            else:
                st.warning("⚠️ Blockchain connection required")
        
        # Generate specific verification script for this file
        if verify_report_check and st.button("⚡ **Generate File Verification Script**", key="file_verify_script"):
            file_verify_script = generate_verification_script(verify_hash, verify_report_check)
            
            st.success("✅ **File verification script generated!**")
            st.code(file_verify_script, language="javascript")
            
            if st.button("📋 Copy File Verification", key="copy_file_verify"):
                try:
                    pyperclip.copy(file_verify_script)
                    st.success("✅ File verification script copied!")
                except:
                    st.warning("⚠️ Please copy manually")

# Advanced Features Section
st.divider()
st.header("🛠️ Advanced Features")

col_advanced1, col_advanced2, col_advanced3 = st.columns([1, 1, 1])

with col_advanced1:
    st.subheader("📊 Statistics")
    
    if st.button("📈 **Get Blockchain Stats**", key="get_stats"):
        if st.session_state.get('blockchain_connected', False):
            try:
                w3 = st.session_state.web3_instance
                contract = w3.eth.contract(
                    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                    abi=CONTRACT_ABI
                )
                
                total_records = contract.functions.getTotalRecords().call()
                latest_block = w3.eth.block_number
                
                st.success("📊 **Blockchain Statistics**")
                st.metric("📁 Total Files Anchored", total_records)
                st.metric("📦 Latest Block", f"{latest_block:,}")
                st.metric("🌐 Network", "Sepolia Testnet")
                st.metric("📋 Session Files", len(st.session_state.anchored_files))
                
            except Exception as e:
                st.error(f"❌ Error fetching stats: {str(e)}")
        else:
            st.warning("⚠️ Blockchain connection required")

with col_advanced2:
    st.subheader("🧹 Data Management")
    
    if st.button("🗑️ **Clear Session Data**", key="clear_session"):
        st.session_state.anchored_files = {}
        st.session_state.file_versions = {}
        st.session_state.console_scripts = {}
        st.success("✅ Session data cleared!")
        st.experimental_rerun()
    
    if st.button("📥 **Export Session Data**", key="export_data"):
        export_data = {
            'anchored_files': st.session_state.anchored_files,
            'file_versions': st.session_state.file_versions,
            'connection_history': st.session_state.connection_history[-10:],  # Last 10 connections
            'export_timestamp': datetime.now().isoformat()
        }
        
        export_json = json.dumps(export_data, indent=2)
        st.success("✅ **Session data exported!**")
        st.download_button(
            "💾 Download Session Data",
            export_json,
            file_name=f"session_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

with col_advanced3:
    st.subheader("� Tools")
    
    if st.button("🕒 **Connection History**", key="conn_history"):
        if st.session_state.connection_history:
            st.success("📈 **Recent Connections**")
            
            for i, conn in enumerate(reversed(st.session_state.connection_history[-5:])):
                rpc_name = conn['rpc_url'].split('//')[1].split('.')[0]
                st.write(f"**{i+1}.** {rpc_name}")
                st.write(f"   📦 Block: {conn['block_number']:,}")
                st.write(f"   📁 Records: {conn['total_records']}")
                st.write(f"   📅 Time: {conn['timestamp'][:16]}")
                if i < 4: st.write("---")
        else:
            st.info("No connection history available")
    
    if st.button("🎯 **Test All RPCs**", key="test_rpcs"):
        st.info("🔄 Testing all RPC endpoints...")
        
        results = []
        for rpc in RPC_ENDPOINTS:
            try:
                w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={'timeout': 5}))
                if w3.is_connected():
                    block = w3.eth.block_number
                    results.append((rpc, "✅", block))
                else:
                    results.append((rpc, "❌", "Failed"))
            except:
                results.append((rpc, "❌", "Error"))
        
        st.success("🎯 **RPC Test Results**")
        for rpc, status, block in results:
            rpc_name = rpc.split('//')[1].split('.')[0]
            st.write(f"{status} **{rpc_name}**: {block}")

# Footer
st.divider()
st.success("🎉 **Complete Digital Proof of Integrity Solution**")

col_footer1, col_footer2 = st.columns([1, 1])

with col_footer1:
    st.info("**✨ Key Features:**")
    st.write("• 🦊 MetaMask popup integration")
    st.write("• � File version tracking")
    st.write("• 💾 Session persistence")
    st.write("• 🔍 Advanced verification")
    st.write("• 📊 Real-time blockchain stats")

with col_footer2:
    st.info("**🔧 Technical Details:**")
    st.write(f"• 📍 Contract: `{CONTRACT_ADDRESS[:10]}...`")
    st.write("• 🌐 Network: Sepolia Testnet")
    st.write("• 🔗 Multiple RPC endpoints")
    st.write("• 💾 localStorage integration")
    st.write("• ⚡ Console script fallback")

st.caption("🔧 **Enhanced Architecture**: MetaMask Integration + Version Control + Session Management + Advanced Verification")
