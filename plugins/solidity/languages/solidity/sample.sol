// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title A shared piggy bank.
contract Bank {
    address public immutable owner;
    mapping(address => uint256) private balances;

    event Deposit(address indexed from, uint256 amount);
    error NotEnough(uint256 have);

    struct Entry {
        uint256 amount;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "not the owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {
        balances[msg.sender] += msg.value;
        emit Deposit(msg.sender, msg.value);
    }

    function withdraw(uint256 amount) external {
        if (balances[msg.sender] < amount) revert NotEnough(balances[msg.sender]);
        balances[msg.sender] -= amount;
        payable(msg.sender).transfer(amount);
    }
}
