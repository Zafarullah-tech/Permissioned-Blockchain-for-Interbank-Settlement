"""
Block Module for Permissioned Blockchain
Defines the structure of a blockchain block using linked list design
"""

import hashlib
import json
from datetime import datetime

class Block:
    """
    Represents a single block in the blockchain
    
    Structure:
    - index: Position in chain
    - timestamp: When block was created
    - transactions: List of encrypted transactions
    - previous_hash: Hash of previous block (linking mechanism)
    - hash: SHA-256 hash of this block
    - authority_signature: Digital signature from validator node
    - next: Pointer to next block (linked list)
    """
    
    def __init__(self, index, transactions, previous_hash, authority_signature=None):
        """
        Initialize a new block
        
        Args:
            index: Block position in chain
            transactions: List of transaction dictionaries
            previous_hash: Hash of the previous block
            authority_signature: Digital signature from authority node
        """
        self.index = index
        self.timestamp = datetime.now().isoformat()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.authority_signature = authority_signature
        self.next = None  # Pointer to next block (linked list)
        
        # Calculate block hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        """
        Calculate SHA-256 hash of the block
        
        The hash includes:
        - Block index
        - Timestamp
        - All transactions
        - Previous block's hash
        
        Returns:
            str: 64-character hexadecimal hash
        """
        # Create a dictionary of block data (excluding hash and next pointer)
        block_data = {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash
        }
        
        # Convert to JSON string (sorted keys for consistency)
        block_string = json.dumps(block_data, sort_keys=True)
        
        # Calculate SHA-256 hash
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def recalculate_hash(self):
        """
        Recalculate hash (used for tamper detection)
        
        Returns:
            str: New hash value
        """
        return self.calculate_hash()
    
    def add_authority_signature(self, signature):
        """
        Add digital signature from authority node
        
        Args:
            signature: Base64-encoded RSA signature
        """
        self.authority_signature = signature
    
    def to_dict(self):
        """
        Convert block to dictionary (for JSON serialization)
        
        Returns:
            dict: Block data as dictionary
        """
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'hash': self.hash,
            'authority_signature': self.authority_signature,
            'transaction_count': len(self.transactions)
        }
    
    def display(self):
        """
        Display block information in readable format
        """
        print(f"\n{'='*60}")
        print(f"BLOCK #{self.index}")
        print(f"{'='*60}")
        print(f"Timestamp: {self.timestamp}")
        print(f"Hash: {self.hash}")
        print(f"Previous Hash: {self.previous_hash}")
        print(f"Transactions: {len(self.transactions)}")
        print(f"Authority Signature: {'✓ Signed' if self.authority_signature else '✗ Unsigned'}")
        
        if self.transactions:
            print(f"\nTransactions in this block:")
            for i, tx in enumerate(self.transactions, 1):
                print(f"  {i}. {tx.get('from_bank', 'N/A')} → {tx.get('to_bank', 'N/A')}: "
                      f"{tx.get('amount', 'N/A')} PKR")
        print(f"{'='*60}")
    
    def __str__(self):
        """String representation of block"""
        return (f"Block(index={self.index}, hash={self.hash[:16]}..., "
                f"transactions={len(self.transactions)})")
    
    def __repr__(self):
        """Official representation of block"""
        return self.__str__()


class GenesisBlock(Block):
    """
    Special class for the first block in the blockchain
    The genesis block has no previous hash and no transactions
    """
    
    def __init__(self):
        """Initialize genesis block"""
        super().__init__(
            index=0,
            transactions=[],
            previous_hash="0" * 64,  # 64 zeros (SHA-256 length)
            authority_signature="GENESIS"
        )
    
    def display(self):
        """Display genesis block"""
        print(f"\n{'='*60}")
        print(f"🔷 GENESIS BLOCK (Block #0)")
        print(f"{'='*60}")
        print(f"Timestamp: {self.timestamp}")
        print(f"Hash: {self.hash}")
        print(f"Previous Hash: {self.previous_hash}")
        print(f"Note: This is the first block in the chain")
        print(f"{'='*60}")


# Testing the Block class
if __name__ == "__main__":
    print("=== Block Module Test ===\n")
    
    # 1. Create genesis block
    print("1. Creating Genesis Block...")
    genesis = GenesisBlock()
    genesis.display()
    
    # 2. Create regular block with transactions
    print("\n2. Creating Regular Block...")
    transactions = [
        {
            'from_bank': 'StateBank',
            'to_bank': 'CommercialBank',
            'amount': 100000,
            'encrypted_payload': 'base64_encrypted_data_here'
        },
        {
            'from_bank': 'CommercialBank',
            'to_bank': 'NationalBank',
            'amount': 50000,
            'encrypted_payload': 'base64_encrypted_data_here'
        }
    ]
    
    block1 = Block(
        index=1,
        transactions=transactions,
        previous_hash=genesis.hash
    )
    block1.display()
    
    # 3. Test hash recalculation (tamper detection)
    print("\n3. Testing Tamper Detection...")
    original_hash = block1.hash
    print(f"Original Hash: {original_hash}")
    
    # Simulate tampering
    block1.transactions[0]['amount'] = 999999
    new_hash = block1.recalculate_hash()
    print(f"Hash After Tampering: {new_hash}")
    print(f"Tampered: {original_hash != new_hash}")
    
    # 4. Test linked list structure
    print("\n4. Testing Linked List Structure...")
    genesis.next = block1
    print(f"Genesis → Block1: {genesis.next.index}")
    print(f"Chain: {genesis} → {block1}")
    
    print("\n✓ Block module test complete!")
