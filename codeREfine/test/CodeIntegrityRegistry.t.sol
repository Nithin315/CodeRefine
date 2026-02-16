//SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/CodeIntegrityRegistry.sol";

contract CodeIntegrityRegistryTest is Test {
    CodeIntegrityRegistry registry;

    address developer = address(0x123);

    function setUp() public {
        registry = new CodeIntegrityRegistry();
    }

    function testStoreAndVerifyCode() public {
        vm.prank(developer);

        bytes32 hash = keccak256(abi.encodePacked("sample code"));

        registry.storeCode("user/repo", "src/main.sol", hash);

        bool exists = registry.verifyCode(developer, "user/repo", "src/main.sol", hash);

        assertTrue(exists);
    }

    function testCannotStoreDuplicate() public {
        bytes32 hash = keccak256(abi.encodePacked("duplicate"));

        vm.prank(developer);
        registry.storeCode("user/repo", "file.sol", hash);

        vm.prank(developer);
        vm.expectRevert("Already stored");

        registry.storeCode("user/repo", "file.sol", hash);
    }

    function testGetRecord() public {
        vm.prank(developer);

        bytes32 hash = keccak256(abi.encodePacked("record test"));

        registry.storeCode("user/repo", "file.sol", hash);

        CodeIntegrityRegistry.CodeRecord memory record = registry.getRecord(developer, "user/repo", "file.sol", hash);

        assertEq(record.developer, developer);
        assertEq(record.repository, "user/repo");
        assertEq(record.filePath, "file.sol");
        assertEq(record.codeHash, hash);
        assertTrue(record.timestamp > 0);
    }
}
