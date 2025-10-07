const { ethers } = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  console.log("Deploying ProofOfIntegrity contract...");

  // Get the contract factory
  const ProofOfIntegrity = await ethers.getContractFactory("ProofOfIntegrity");

  // Deploy the contract
  const proofOfIntegrity = await ProofOfIntegrity.deploy();
  await proofOfIntegrity.waitForDeployment();

  const contractAddress = await proofOfIntegrity.getAddress();
  console.log("ProofOfIntegrity deployed to:", contractAddress);

  // Save the contract address and ABI for the frontend
  const deploymentInfo = {
    address: contractAddress,
    network: network.name,
    deployedAt: new Date().toISOString(),
  };

  // Create deployment info file
  const deploymentsDir = path.join(__dirname, "..", "deployments");
  if (!fs.existsSync(deploymentsDir)) {
    fs.mkdirSync(deploymentsDir);
  }

  fs.writeFileSync(
    path.join(deploymentsDir, `${network.name}.json`),
    JSON.stringify(deploymentInfo, null, 2)
  );

  // Save ABI
  const artifactPath = path.join(
    __dirname,
    "..",
    "artifacts",
    "contracts",
    "ProofOfIntegrity.sol",
    "ProofOfIntegrity.json"
  );
  
  if (fs.existsSync(artifactPath)) {
    const artifact = JSON.parse(fs.readFileSync(artifactPath, "utf8"));
    fs.writeFileSync(
      path.join(deploymentsDir, "ProofOfIntegrity.json"),
      JSON.stringify(artifact.abi, null, 2)
    );
  }

  console.log("Deployment info saved to deployments/");
  
  // Verify on Etherscan if on a public network
  if (network.name !== "hardhat" && network.name !== "localhost") {
    console.log("Waiting for block confirmations...");
    
    // Wait for a few block confirmations
    await new Promise(resolve => setTimeout(resolve, 30000));
    
    console.log("Verifying contract on Etherscan...");
    try {
      await hre.run("verify:verify", {
        address: contractAddress,
        constructorArguments: [],
      });
    } catch (error) {
      console.log("Verification failed:", error.message);
    }
  }
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
