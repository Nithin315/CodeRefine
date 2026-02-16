// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title Code Integrity Registry
/// @author CodeRefine
/// @notice Stores hashes of AI-reviewed code for verification
contract CodeIntegrityRegistry {
    struct CodeRecord {
        address developer;
        string repository;
        string filePath;
        bytes32 codeHash;
        uint256 timestamp;
    }

    // mapping: unique ID => CodeRecord
    mapping(bytes32 => CodeRecord) private records;

    // event emitted when code is stored
    event CodeStored(
        address indexed developer, string repository, string filePath, bytes32 indexed codeHash, uint256 timestamp
    );

    /// @notice Store reviewed code hash
    /// @param repository GitHub repo name (user/repo)
    /// @param filePath File path in repo
    /// @param codeHash keccak256 hash of the code
    function storeCode(string calldata repository, string calldata filePath, bytes32 codeHash) external {
        require(codeHash != bytes32(0), "Invalid hash");

        bytes32 recordId = keccak256(abi.encodePacked(msg.sender, repository, filePath, codeHash));

        require(records[recordId].timestamp == 0, "Already stored");

        records[recordId] = CodeRecord({
            developer: msg.sender,
            repository: repository,
            filePath: filePath,
            codeHash: codeHash,
            timestamp: block.timestamp
        });

        emit CodeStored(msg.sender, repository, filePath, codeHash, block.timestamp);
    }

    /// @notice Verify if a code hash exists
    function verifyCode(address developer, string calldata repository, string calldata filePath, bytes32 codeHash)
        external
        view
        returns (bool)
    {
        bytes32 recordId = keccak256(abi.encodePacked(developer, repository, filePath, codeHash));

        return records[recordId].timestamp != 0;
    }

    /// @notice Get full record details
    function getRecord(address developer, string calldata repository, string calldata filePath, bytes32 codeHash)
        external
        view
        returns (CodeRecord memory)
    {
        bytes32 recordId = keccak256(abi.encodePacked(developer, repository, filePath, codeHash));

        require(records[recordId].timestamp != 0, "Record not found");

        return records[recordId];
    }
}
