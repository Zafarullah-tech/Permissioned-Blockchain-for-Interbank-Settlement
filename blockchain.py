"""
Blockchain Module - Core Blockchain Implementation
Uses singly linked list structure with tamper detection
"""

import json
import os
from datetime import datetime
from block import Block, GenesisBlock
from transaction import Transaction
from encryption import CryptoManager


class Blockchain:
    """
    Permissioned Blockchain for Interbank Settlement
    
    Features:
    - Singly linked list structure
    - SHA-256 block hashing
    - Chain integrity verification
    - Tamper detection
    - Block validation
    """
    
    def __init__(self, authority_node="CentralBank"):
        """
        Initialize blockchain with genesis block
        
        Args:
            authority_node: Name of authority that validates blocks
        """
        self.head = GenesisBlock()  # First block in chain
        self.authority_node = authority_node
        self.crypto = CryptoManager()
        
        # Create log file
        self.log_file = "blockchain_log.txt"
        self.log(f"Blockchain initialized with authority: {authority_node}")
        
        print(f"✓ Blockchain initialized")
        print(f"✓ Authority Node: {authority_node}")
        print(f"✓ Genesis Block Created: {self.head.hash[:16]}...")
    
    def get_latest_block(self):
        """
        Get the last block in the chain
        
        Returns:
            Block: Last block in linked list
        """
        current = self.head
        while current.next is not None:
            current = current.next
        return current
    
    def get_chain_length(self):
        """
        Get total number of blocks in chain
        
        Returns:
            int: Chain length
        """
        count = 0
        current = self.head
        while current is not None:
            count += 1
            current = current.next
        return count
    
    def add_block(self, transactions, authority_signature=None):
        """
        Add a new block to the chain
        
        Args:
            transactions: List of transaction dictionaries
            authority_signature: Digital signature from authority node
            
        Returns:
            Block: Newly created block
        """
        latest_block = self.get_latest_block()
        
        # Create new block
        new_block = Block(
            index=latest_block.index + 1,
            transactions=transactions,
            previous_hash=latest_block.hash,
            authority_signature=authority_signature
        )
        
        # Link to chain
        latest_block.next = new_block
        
        self.log(f"Block #{new_block.index} added with {len(transactions)} transactions")
        
        print(f"✓ Block #{new_block.index} added to chain")
        print(f"  Hash: {new_block.hash[:16]}...")
        print(f"  Transactions: {len(transactions)}")
        
        return new_block
    
    def verify_chain_integrity(self):
        """
        Verify entire blockchain for tampering
        
        Checks:
        1. Each block's hash is correct
        2. Each block's previous_hash matches previous block's hash
        3. Chain linkage is intact
        
        Returns:
            tuple: (is_valid, list of issues)
        """
        issues = []
        current = self.head
        block_number = 0
        
        while current is not None:
            # Check 1: Verify block hash
            recalculated_hash = current.recalculate_hash()
            if current.hash != recalculated_hash:
                issues.append(f"Block #{block_number}: Hash mismatch (tampered)")
            
            # Check 2: Verify chain linkage (except genesis block)
            if current.next is not None:
                if current.next.previous_hash != current.hash:
                    issues.append(f"Block #{block_number+1}: Previous hash doesn't match")
            
            current = current.next
            block_number += 1
        
        is_valid = len(issues) == 0
        
        if is_valid:
            self.log(f"Chain verification: VALID ({block_number} blocks)")
        else:
            self.log(f"Chain verification: INVALID - {len(issues)} issues found")
        
        return is_valid, issues
    
    def detect_tampering(self):
        """
        Detect any tampering in the blockchain
        
        Returns:
            dict: Tampering report
        """
        is_valid, issues = self.verify_chain_integrity()
        
        report = {
            'chain_valid': is_valid,
            'total_blocks': self.get_chain_length(),
            'issues': issues,
            'timestamp': datetime.now().isoformat()
        }
        
        return report
    
    def get_all_blocks(self):
        """
        Get all blocks as a list
        
        Returns:
            list: All blocks in chain
        """
        blocks = []
        current = self.head
        while current is not None:
            blocks.append(current)
            current = current.next
        return blocks
    
    def get_block_by_index(self, index):
        """
        Get block by its index
        
        Args:
            index: Block index
            
        Returns:
            Block: Block at specified index or None
        """
        current = self.head
        while current is not None:
            if current.index == index:
                return current
            current = current.next
        return None
    
    def display_chain(self):
        """Display entire blockchain"""
        print(f"\n{'='*70}")
        print(f"BLOCKCHAIN - {self.authority_node}")
        print(f"{'='*70}")
        print(f"Total Blocks: {self.get_chain_length()}")
        print(f"Latest Block: #{self.get_latest_block().index}")
        print(f"{'='*70}")
        
        current = self.head
        while current is not None:
            current.display()
            if current.next:
                print("         ↓")
            current = current.next
        
        print(f"\n{'='*70}")
    
    def get_transaction_history(self, bank_name=None):
        """
        Get transaction history for a specific bank or all banks
        
        Args:
            bank_name: Bank name to filter (None = all)
            
        Returns:
            list: Transactions
        """
        transactions = []
        current = self.head.next  # Skip genesis block
        
        while current is not None:
            for tx in current.transactions:
                if bank_name is None:
                    transactions.append(tx)
                elif tx.get('from_bank') == bank_name or tx.get('to_bank') == bank_name:
                    transactions.append(tx)
            current = current.next
        
        return transactions
    
    def export_chain_to_json(self, filename="blockchain_export.json"):
        """
        Export blockchain to JSON file
        
        Args:
            filename: Output filename
        """
        blocks = []
        current = self.head
        
        while current is not None:
            blocks.append(current.to_dict())
            current = current.next
        
        export_data = {
            'authority_node': self.authority_node,
            'chain_length': len(blocks),
            'export_timestamp': datetime.now().isoformat(),
            'blocks': blocks
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        self.log(f"Blockchain exported to {filename}")
        print(f"✓ Blockchain exported to {filename}")
    
    def log(self, message):
        """
        Log blockchain operations to file
        
        Args:
            message: Log message
        """
        timestamp = datetime.now().isoformat()
        log_entry = f"[{timestamp}] {message}\n"
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    
    def __str__(self):
        """String representation"""
        return f"Blockchain(blocks={self.get_chain_length()}, authority={self.authority_node})"
    
    def __repr__(self):
        return self.__str__()


# Testing the Blockchain
if __name__ == "__main__":
    print("=== Blockchain Core Test ===\n")
    
    # 1. Initialize blockchain
    print("1. Initializing Blockchain...")
    blockchain = Blockchain(authority_node="CentralBank")
    print()
    
    # 2. Add some blocks
    print("2. Adding Blocks...")
    
    # Block 1
    tx1 = [
        {
            'from_bank': 'StateBank',
            'to_bank': 'CommercialBank',
            'amount': 500000,
            'encrypted_payload': 'encrypted_data_1'
        }
    ]
    blockchain.add_block(tx1, authority_signature="auth_sig_1")
    
    # Block 2
    tx2 = [
        {
            'from_bank': 'CommercialBank',
            'to_bank': 'NationalBank',
            'amount': 250000,
            'encrypted_payload': 'encrypted_data_2'
        },
        {
            'from_bank': 'NationalBank',
            'to_bank': 'StateBank',
            'amount': 100000,
            'encrypted_payload': 'encrypted_data_3'
        }
    ]
    blockchain.add_block(tx2, authority_signature="auth_sig_2")
    print()
    
    # 3. Display chain
    print("3. Displaying Blockchain...")
    blockchain.display_chain()
    
    # 4. Verify integrity
    print("\n4. Verifying Chain Integrity...")
    is_valid, issues = blockchain.verify_chain_integrity()
    print(f"Chain Valid: {is_valid}")
    if issues:
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("  ✓ No issues found")
    
    # 5. Simulate tampering
    print("\n5. Simulating Tampering...")
    block1 = blockchain.get_block_by_index(1)
    print(f"Original Hash: {block1.hash}")
    
    # Tamper with transaction
    block1.transactions[0]['amount'] = 999999999
    
    print("\n6. Re-verifying After Tampering...")
    report = blockchain.detect_tampering()
    print(f"Chain Valid: {report['chain_valid']}")
    print(f"Issues Found: {len(report['issues'])}")
    for issue in report['issues']:
        print(f"  - {issue}")
    
    # 7. Export chain
    print("\n7. Exporting Blockchain...")
    blockchain.export_chain_to_json()
    
    print("\n✓ Blockchain core test complete!")
