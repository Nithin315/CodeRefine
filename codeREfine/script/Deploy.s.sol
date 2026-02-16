//SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Script.sol";
import "../src/CodeIntegrityRegistry.sol";

contract DeployCodeIntegrity is Script {
    function run() external returns (CodeIntegrityRegistry) {
        vm.startBroadcast();

        CodeIntegrityRegistry registry = new CodeIntegrityRegistry();

        vm.stopBroadcast();

        return registry;
    }
}
