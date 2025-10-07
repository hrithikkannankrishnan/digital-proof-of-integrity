const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("ProofOfIntegrity", function () {
  let proofOfIntegrity;
  let owner;
  let addr1;

  beforeEach(async function () {
    [owner, addr1] = await ethers.getSigners();
    
    const ProofOfIntegrity = await ethers.getContractFactory("ProofOfIntegrity");
    proofOfIntegrity = await ProofOfIntegrity.deploy();
    await proofOfIntegrity.waitForDeployment();
  });

  describe("Anchoring Records", function () {
    it("Should anchor a new record successfully", async function () {
      const reportId = "ACME-2025Q3-v1";
      const fileHash = "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890";
      const mimeType = "application/pdf";
      const submitter = "did:org:acme-bank";

      await expect(
        proofOfIntegrity.anchorRecord(reportId, fileHash, mimeType, submitter)
      ).to.emit(proofOfIntegrity, "RecordAnchored")
       .withArgs(reportId, fileHash, submitter, await ethers.provider.getBlockNumber() + 1);

      expect(await proofOfIntegrity.recordExists(reportId)).to.be.true;
      expect(await proofOfIntegrity.getTotalRecords()).to.equal(1);
    });

    it("Should update existing record", async function () {
      const reportId = "ACME-2025Q3-v1";
      const fileHash1 = "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890";
      const fileHash2 = "b1c2d3e4f5g6789012345678901234567890123456789012345678901234567891";
      const mimeType = "application/pdf";
      const submitter = "did:org:acme-bank";

      // Anchor first record
      await proofOfIntegrity.anchorRecord(reportId, fileHash1, mimeType, submitter);
      
      // Update with new hash
      await expect(
        proofOfIntegrity.anchorRecord(reportId, fileHash2, mimeType, submitter)
      ).to.emit(proofOfIntegrity, "RecordUpdated")
       .withArgs(reportId, fileHash1, fileHash2, await ethers.provider.getBlockNumber() + 1);

      expect(await proofOfIntegrity.getTotalRecords()).to.equal(1);
    });

    it("Should reject invalid inputs", async function () {
      await expect(
        proofOfIntegrity.anchorRecord("", "hash", "mime", "submitter")
      ).to.be.revertedWith("Report ID cannot be empty");

      await expect(
        proofOfIntegrity.anchorRecord("id", "invalidhash", "mime", "submitter")
      ).to.be.revertedWith("Invalid SHA256 hash length");

      await expect(
        proofOfIntegrity.anchorRecord("id", "a".repeat(64), "mime", "")
      ).to.be.revertedWith("Submitter cannot be empty");
    });
  });

  describe("Retrieving Records", function () {
    beforeEach(async function () {
      await proofOfIntegrity.anchorRecord(
        "ACME-2025Q3-v1",
        "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890",
        "application/pdf",
        "did:org:acme-bank"
      );
    });

    it("Should retrieve existing record", async function () {
      const record = await proofOfIntegrity.getRecord("ACME-2025Q3-v1");
      
      expect(record.reportId).to.equal("ACME-2025Q3-v1");
      expect(record.fileHashSha256).to.equal("a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890");
      expect(record.mimeType).to.equal("application/pdf");
      expect(record.submittedBy).to.equal("did:org:acme-bank");
      expect(record.exists).to.be.true;
    });

    it("Should reject non-existent record", async function () {
      await expect(
        proofOfIntegrity.getRecord("NON-EXISTENT")
      ).to.be.revertedWith("Record does not exist");
    });
  });

  describe("Verifying Integrity", function () {
    beforeEach(async function () {
      await proofOfIntegrity.anchorRecord(
        "ACME-2025Q3-v1",
        "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890",
        "application/pdf",
        "did:org:acme-bank"
      );
    });

    it("Should verify matching hash", async function () {
      const isValid = await proofOfIntegrity.verifyIntegrity(
        "ACME-2025Q3-v1",
        "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890"
      );
      expect(isValid).to.be.true;
    });

    it("Should reject non-matching hash", async function () {
      const isValid = await proofOfIntegrity.verifyIntegrity(
        "ACME-2025Q3-v1",
        "b1c2d3e4f5g6789012345678901234567890123456789012345678901234567891"
      );
      expect(isValid).to.be.false;
    });
  });
});
