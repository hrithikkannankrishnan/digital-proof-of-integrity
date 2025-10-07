// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title ProofOfIntegrity
 * @dev Smart contract for anchoring and verifying file integrity proofs on blockchain
 */
contract ProofOfIntegrity {
    
    struct IntegrityRecord {
        string reportId;
        string fileHashSha256;
        string mimeType;
        string submittedBy;
        uint256 timestamp;
        bool exists;
    }
    
    // Mapping from report ID to integrity record
    mapping(string => IntegrityRecord) private records;
    
    // Array to keep track of all report IDs
    string[] private reportIds;
    
    // Events
    event RecordAnchored(
        string indexed reportId,
        string fileHashSha256,
        string submittedBy,
        uint256 timestamp
    );
    
    event RecordUpdated(
        string indexed reportId,
        string oldHash,
        string newHash,
        uint256 timestamp
    );
    
    /**
     * @dev Anchor a new integrity record or update existing one
     * @param reportId Unique identifier for the report
     * @param fileHashSha256 SHA256 hash of the file
     * @param mimeType MIME type of the file
     * @param submittedBy Identity of the submitter (e.g., DID)
     */
    function anchorRecord(
        string memory reportId,
        string memory fileHashSha256,
        string memory mimeType,
        string memory submittedBy
    ) public {
        require(bytes(reportId).length > 0, "Report ID cannot be empty");
        require(bytes(fileHashSha256).length == 64, "Invalid SHA256 hash length");
        require(bytes(submittedBy).length > 0, "Submitter cannot be empty");
        
        bool isUpdate = records[reportId].exists;
        string memory oldHash = records[reportId].fileHashSha256;
        
        // Store the record
        records[reportId] = IntegrityRecord({
            reportId: reportId,
            fileHashSha256: fileHashSha256,
            mimeType: mimeType,
            submittedBy: submittedBy,
            timestamp: block.timestamp,
            exists: true
        });
        
        // Add to reportIds array if it's a new record
        if (!isUpdate) {
            reportIds.push(reportId);
            emit RecordAnchored(reportId, fileHashSha256, submittedBy, block.timestamp);
        } else {
            emit RecordUpdated(reportId, oldHash, fileHashSha256, block.timestamp);
        }
    }
    
    /**
     * @dev Retrieve an integrity record by report ID
     * @param reportId The report ID to look up
     * @return The integrity record
     */
    function getRecord(string memory reportId) 
        public 
        view 
        returns (IntegrityRecord memory) 
    {
        require(records[reportId].exists, "Record does not exist");
        return records[reportId];
    }
    
    /**
     * @dev Check if a record exists for a given report ID
     * @param reportId The report ID to check
     * @return True if record exists, false otherwise
     */
    function recordExists(string memory reportId) public view returns (bool) {
        return records[reportId].exists;
    }
    
    /**
     * @dev Verify file integrity against stored record
     * @param reportId The report ID to verify against
     * @param fileHashSha256 The current file hash to verify
     * @return True if hashes match, false otherwise
     */
    function verifyIntegrity(
        string memory reportId,
        string memory fileHashSha256
    ) public view returns (bool) {
        require(records[reportId].exists, "Record does not exist");
        return keccak256(abi.encodePacked(records[reportId].fileHashSha256)) == 
               keccak256(abi.encodePacked(fileHashSha256));
    }
    
    /**
     * @dev Get total number of records
     * @return Total count of records
     */
    function getTotalRecords() public view returns (uint256) {
        return reportIds.length;
    }
    
    /**
     * @dev Get report ID by index
     * @param index The index to retrieve
     * @return The report ID at the given index
     */
    function getReportIdByIndex(uint256 index) public view returns (string memory) {
        require(index < reportIds.length, "Index out of bounds");
        return reportIds[index];
    }
    
    /**
     * @dev Get all report IDs (use with caution for large datasets)
     * @return Array of all report IDs
     */
    function getAllReportIds() public view returns (string[] memory) {
        return reportIds;
    }
}
