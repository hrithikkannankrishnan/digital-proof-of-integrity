// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title ProofOfIntegritySimple
 * @dev Simplified smart contract for anchoring file integrity proofs
 */
contract ProofOfIntegritySimple {
    
    struct Record {
        string reportId;
        string fileHash;
        address submitter;
        uint256 timestamp;
    }
    
    mapping(string => Record) public records;
    string[] public reportIds;
    
    event RecordAnchored(string reportId, string fileHash, address submitter);
    
    function anchorRecord(string memory reportId, string memory fileHash) public {
        require(bytes(reportId).length > 0, "Empty report ID");
        require(bytes(fileHash).length == 64, "Invalid hash");
        
        // Store record
        records[reportId] = Record({
            reportId: reportId,
            fileHash: fileHash,
            submitter: msg.sender,
            timestamp: block.timestamp
        });
        
        reportIds.push(reportId);
        emit RecordAnchored(reportId, fileHash, msg.sender);
    }
    
    function verifyIntegrity(string memory reportId, string memory fileHash) 
        public view returns (bool) {
        return keccak256(bytes(records[reportId].fileHash)) == keccak256(bytes(fileHash));
    }
    
    function getRecord(string memory reportId) 
        public view returns (Record memory) {
        return records[reportId];
    }
    
    function getTotalRecords() public view returns (uint256) {
        return reportIds.length;
    }
}
