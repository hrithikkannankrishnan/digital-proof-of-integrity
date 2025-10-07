import streamlit as st
import hashlib
import json
import pyperclip
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Digital Proof of Integrity - Clean Version", 
    page_icon="🔐", 
    layout="wide"
)

# Contract configuration  
CONTRACT_ADDRESS = "0x950fb7b4718f24b10263585accb987bbe724e867"

# Working RPC endpoints for Sepolia
RPC_ENDPOINTS = [
    "https://sepolia.gateway.tenderly.co",
    "https://sepolia.rpc.thirdweb.com", 
    "https://eth-sepolia.public.blastapi.io",
    "https://sepolia.drpc.org"
]

def calculate_sha256(data):
    """Calculate SHA256 hash of data"""
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def test_blockchain_connection():
    """Test connection to Sepolia with working RPC endpoints"""
    try:
        from web3 import Web3
        
        for rpc_url in RPC_ENDPOINTS:
            try:
                w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': 10}))
                if w3.is_connected():
                    latest_block = w3.eth.block_number
                    return True, rpc_url, latest_block, None, w3
            except Exception as e:
                continue
                
        return False, None, None, "All RPC endpoints failed", None
    except ImportError:
        return False, None, None, "Web3 not installed", None

def generate_console_script(file_hash, filename, report_id):
    """Generate JavaScript console script for blockchain anchoring"""
    timestamp = datetime.now().isoformat()
    
    script = f"""
// 🔐 Digital Proof of Integrity - Console Script
// Generated: {timestamp}
// File: {filename}
// Hash: {file_hash}
// Report ID: {report_id}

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
    document.head.appendChild(script);
}} else {{
    console.log("✅ Web3 already available");
    executeAnchoring();
}}

async function executeAnchoring() {{
    try {{
        // Connect to Sepolia
        console.log("🌐 Connecting to Sepolia network...");
        const web3 = new Web3('{RPC_ENDPOINTS[0]}');
        
        const blockNumber = await web3.eth.getBlockNumber();
        console.log("✅ Connected! Latest block:", blockNumber);
        
        // Connect to MetaMask
        console.log("🦊 Requesting MetaMask connection...");
        if (typeof window.ethereum !== 'undefined') {{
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
                console.log("ℹ️ Already on Sepolia or switch failed");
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
            
            const metamaskWeb3 = new Web3(window.ethereum);
            const contract = new metamaskWeb3.eth.Contract(contractABI, contractAddress);
            
            console.log("📝 Transaction details:");
            console.log("   Report ID: {report_id}");
            console.log("   File Hash: {file_hash}");
            console.log("   Submitted By:", accounts[0]);
            
            // Execute transaction
            console.log("🚀 Sending transaction...");
            const result = await contract.methods.anchorRecord(
                "{report_id}",
                "{file_hash}",
                "application/octet-stream",
                accounts[0]
            ).send({{ from: accounts[0] }});
            
            console.log("✅ SUCCESS! Transaction completed:");
            console.log("   Transaction Hash:", result.transactionHash);
            console.log("   Block Number:", result.blockNumber);
            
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
                timestamp: new Date().toISOString()
            }};
            
            localStorage.setItem('anchor_' + "{file_hash}", JSON.stringify(anchorData));
            console.log("✅ Anchor data saved to localStorage");
            
        }} else {{
            console.error("❌ MetaMask not detected!");
        }}
        
    }} catch (error) {{
        console.error("❌ Error during anchoring:", error);
    }}
}}
"""
    return script

def generate_verification_script(file_hash, report_id=None):
    """Generate verification script"""
    
    if report_id:
        # Direct verification with known Report ID
        script = f"""
// 🔍 Direct Verification with Report ID
console.log("🔍 Verifying file with Report ID: {report_id}");

const web3 = new Web3('{RPC_ENDPOINTS[0]}');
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

const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');

contract.methods.verifyIntegrity('{report_id}', '{file_hash}').call()
    .then(result => {{
        if (result) {{
            console.log('%c✅ HASH VERIFIED ON BLOCKCHAIN!', 'color: green; font-size: 16px; font-weight: bold;');
            console.log('🎉 File is authentic and unchanged!');
        }} else {{
            console.log('%c❌ HASH NOT FOUND!', 'color: red; font-size: 16px;');
            console.log('⚠️ File may have been modified or never anchored');
        }}
    }})
    .catch(error => console.error('❌ Error:', error));
"""
    else:
        # Check localStorage first
        script = f"""
// 🔍 Smart Verification (checks localStorage first)
console.log("🔍 Smart verification for hash: {file_hash}");

// Check localStorage first
const stored = localStorage.getItem('anchor_{file_hash}');
if (stored) {{
    const data = JSON.parse(stored);
    console.log("✅ Found in localStorage:");
    console.log("Report ID:", data.reportId);
    console.log("File Name:", data.fileName);
    console.log("Transaction:", data.txHash);
    
    // Verify on blockchain
    const web3 = new Web3('{RPC_ENDPOINTS[0]}');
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
    
    const contract = new web3.eth.Contract(contractABI, '{CONTRACT_ADDRESS}');
    
    contract.methods.verifyIntegrity(data.reportId, '{file_hash}').call()
        .then(result => {{
            if (result) {{
                console.log('%c✅ BLOCKCHAIN VERIFICATION PASSED!', 'color: green; font-size: 16px; font-weight: bold;');
            }} else {{
                console.log('%c❌ BLOCKCHAIN VERIFICATION FAILED!', 'color: red; font-size: 16px;');
            }}
        }})
        .catch(error => console.error('❌ Verification error:', error));
        
}} else {{
    console.log("⚠️ No localStorage data found for this hash");
    console.log("💡 You need the Report ID to verify this file");
}}
"""
    
    return script

# Initialize session state
if 'console_scripts' not in st.session_state:
    st.session_state.console_scripts = {}

# Main UI
st.title("🔐 Digital Proof of Integrity - Clean Version")
st.caption("**Simplified and reliable blockchain file integrity verification**")

# Connection Status
st.subheader("🌐 Network Connection Status")

with st.spinner("🔄 Testing Sepolia connection..."):
    connected, active_rpc, latest_block, error, w3_instance = test_blockchain_connection()
    
    if connected:
        st.session_state.blockchain_connected = True
        st.session_state.web3_instance = w3_instance
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.success("✅ **Connected to Sepolia**")
            st.metric("📦 Latest Block", f"{latest_block:,}")
        with col2:
            rpc_name = active_rpc.split('//')[1].split('.')[0]
            st.info(f"🔗 **Active RPC**: {rpc_name}")
        
        st.success("🎯 **All systems operational** - Ready for file anchoring!")
    else:
        st.error(f"❌ **Cannot connect to Sepolia network**: {error}")

st.divider()

# File Upload Section
st.subheader("📁 File Upload & Hash Generation")

uploaded_file = st.file_uploader(
    "Choose a file to anchor on blockchain",
    type=None,
    help="Upload any file to generate its SHA256 hash"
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
    
    # Generate Report ID
    st.subheader("📋 Report ID Configuration")
    report_id = st.text_input(
        "Enter Report ID for this file:",
        value=f"file_{int(datetime.now().timestamp() * 1000)}",
        help="Unique identifier for this file on blockchain"
    )
    
    # Console Script Generation Section
    st.subheader("🚀 Blockchain Anchoring")
    
    if st.button("🎯 **Generate Anchoring Script**", type="primary"):
        script = generate_console_script(file_hash, uploaded_file.name, report_id)
        
        st.success("✅ **Anchoring script generated!**")
        
        # Instructions
        st.info("""
        **📋 Instructions:**
        1. **Copy** the script below
        2. **Open** browser console (F12 → Console tab)
        3. **Paste** and press Enter
        4. **Follow** MetaMask prompts
        5. **Confirm** transaction
        """)
        
        # Script display
        col_script1, col_script2 = st.columns([4, 1])
        
        with col_script1:
            st.code(script, language="javascript")
        
        with col_script2:
            st.write("")
            st.write("")
            if st.button("📋 **Copy Script**", key=f"copy_script_{file_hash}"):
                try:
                    pyperclip.copy(script)
                    st.success("✅ Copied!")
                    st.balloons()
                except:
                    st.warning("⚠️ Copy manually")
        
        # Store report ID for verification
        st.session_state[f"report_id_{file_hash}"] = report_id

# Verification Section
st.divider()
st.subheader("🔍 File Verification")

col_verify1, col_verify2 = st.columns([1, 1])

with col_verify1:
    st.info("**🔍 Verify Previously Uploaded File**")
    
    verify_file = st.file_uploader(
        "Upload file to verify",
        type=None,
        key="verify_file"
    )
    
    if verify_file:
        verify_hash = calculate_sha256(verify_file.read())
        st.code(verify_hash, language="text")
        
        # Check if we have the report ID for this hash
        stored_report_id = st.session_state.get(f"report_id_{verify_hash}")
        
        if stored_report_id:
            st.success(f"✅ Found Report ID: `{stored_report_id}`")
            
            if st.button("🔍 **Verify on Blockchain**", key="verify_stored"):
                verify_script = generate_verification_script(verify_hash, stored_report_id)
                
                st.success("✅ **Verification script generated!**")
                st.code(verify_script, language="javascript")
                
                if st.button("📋 Copy Verification", key="copy_verify_stored"):
                    try:
                        pyperclip.copy(verify_script)
                        st.success("✅ Verification script copied!")
                    except:
                        st.warning("⚠️ Copy manually")
        else:
            st.warning("⚠️ Report ID not found for this file in current session")

with col_verify2:
    st.info("**🔍 Verify with Report ID**")
    
    manual_hash = st.text_input("File Hash (SHA256):", key="manual_hash")
    manual_report_id = st.text_input("Report ID:", key="manual_report_id")
    
    if manual_hash and manual_report_id:
        if st.button("🔍 **Generate Verification Script**", key="verify_manual"):
            verify_script = generate_verification_script(manual_hash, manual_report_id)
            
            st.success("✅ **Verification script generated!**")
            st.code(verify_script, language="javascript")
            
            if st.button("📋 Copy Verification", key="copy_verify_manual"):
                try:
                    pyperclip.copy(verify_script)
                    st.success("✅ Verification script copied!")
                except:
                    st.warning("⚠️ Copy manually")

# Quick Verification
st.divider()
st.subheader("⚡ Quick Smart Verification")
st.info("Upload a file to automatically check if it was anchored before")

quick_verify_file = st.file_uploader(
    "Upload file for quick verification",
    type=None,
    key="quick_verify"
)

if quick_verify_file:
    quick_hash = calculate_sha256(quick_verify_file.read())
    
    if st.button("⚡ **Quick Verify**", key="quick_verify_btn"):
        quick_script = generate_verification_script(quick_hash)
        
        st.success("✅ **Quick verification script generated!**")
        st.info("This will check localStorage first, then attempt blockchain verification")
        st.code(quick_script, language="javascript")
        
        if st.button("📋 Copy Quick Verify", key="copy_quick"):
            try:
                pyperclip.copy(quick_script)
                st.success("✅ Quick verification script copied!")
            except:
                st.warning("⚠️ Copy manually")

# Footer
st.divider()
st.success("🎯 **Clean and Simple**: Focus on core functionality with reliable verification!")
