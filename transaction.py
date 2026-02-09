"""
Transaction Module for Permissioned Blockchain
Handles transaction creation, signing, encryption, and verification
"""

import json
from datetime import datetime
import uuid
from encryption import CryptoManager


class Transaction:
    """
    Represents a bank-to-bank settlement transaction
    
    Structure:
    - transaction_id: Unique identifier
    - from_bank: Sender bank name
    - to_bank: Receiver bank name
    - amount: Transfer amount (PKR)
    - timestamp: When transaction was created
    - encrypted_payload: AES-encrypted transaction details
    - signature: RSA signature of sender bank
    """
    
    def __init__(self, from_bank, to_bank, amount, details=""):
        """
        Initialize a new transaction
        
        Args:
            from_bank: Name of sending bank
            to_bank: Name of receiving bank
            amount: Amount to transfer (PKR)
            details: Additional transaction details
        """
        self.transaction_id = str(uuid.uuid4())[:8]  # Short unique ID
        self.from_bank = from_bank
        self.to_bank = to_bank
        self.amount = amount
        self.details = details
        self.timestamp = datetime.now().isoformat()
        self.encrypted_payload = None
        self.signature = None
        self.encryption_package = None  # Store full encryption data
    
    def get_signable_data(self):
        """
        Get transaction data for signing (before encryption)
        
        Returns:
            dict: Transaction data to be signed
        """
        return {
            'transaction_id': self.transaction_id,
            'from_bank': self.from_bank,
            'to_bank': self.to_bank,
            'amount': self.amount,
            'timestamp': self.timestamp
        }
    
    def sign_transaction(self, crypto_manager):
        """
        Sign transaction with sender's private key
        
        Args:
            crypto_manager: CryptoManager instance
        """
        try:
            # Load sender's private key
            private_key = crypto_manager.load_private_key(self.from_bank)
            
            # Sign the transaction data
            signable_data = self.get_signable_data()
            self.signature = crypto_manager.sign_data(signable_data, private_key)
            
            print(f"✓ Transaction {self.transaction_id} signed by {self.from_bank}")
            
        except FileNotFoundError:
            raise ValueError(f"Private key for {self.from_bank} not found. "
                           f"Generate keys first using crypto_manager.generate_rsa_keypair()")
    
    def verify_signature(self, crypto_manager):
        """
        Verify transaction signature
        
        Args:
            crypto_manager: CryptoManager instance
            
        Returns:
            bool: True if signature is valid
        """
        try:
            # Load sender's public key
            public_key = crypto_manager.load_public_key(self.from_bank)
            
            # Verify signature
            signable_data = self.get_signable_data()
            return crypto_manager.verify_signature(signable_data, self.signature, public_key)
            
        except Exception as e:
            print(f"✗ Signature verification failed: {e}")
            return False
    
    def encrypt_payload(self, crypto_manager):
        """
        Encrypt transaction details using AES
        
        Args:
            crypto_manager: CryptoManager instance
        """
        # Prepare payload
        payload = {
            'transaction_id': self.transaction_id,
            'from_bank': self.from_bank,
            'to_bank': self.to_bank,
            'amount': self.amount,
            'details': self.details,
            'timestamp': self.timestamp
        }
        
        # Encrypt using AES
        self.encryption_package = crypto_manager.encrypt_data(payload)
        self.encrypted_payload = self.encryption_package['ciphertext']
        
        print(f"✓ Transaction {self.transaction_id} payload encrypted")
    
    def decrypt_payload(self, crypto_manager):
        """
        Decrypt transaction payload
        
        Args:
            crypto_manager: CryptoManager instance
            
        Returns:
            dict: Decrypted transaction data
        """
        if not self.encryption_package:
            raise ValueError("No encryption package available for decryption")
        
        return crypto_manager.decrypt_data(self.encryption_package)
    
    def to_dict(self):
        """
        Convert transaction to dictionary for storage in block
        
        Returns:
            dict: Transaction data
        """
        return {
            'transaction_id': self.transaction_id,
            'from_bank': self.from_bank,
            'to_bank': self.to_bank,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'encrypted_payload': self.encrypted_payload,
            'signature': self.signature,
            'encryption_package': self.encryption_package
        }
    
    @staticmethod
    def from_dict(data):
        """
        Create Transaction object from dictionary
        
        Args:
            data: Transaction dictionary
            
        Returns:
            Transaction: Reconstructed transaction object
        """
        tx = Transaction(
            from_bank=data['from_bank'],
            to_bank=data['to_bank'],
            amount=data['amount'],
            details=data.get('details', '')
        )
        tx.transaction_id = data['transaction_id']
        tx.timestamp = data['timestamp']
        tx.encrypted_payload = data.get('encrypted_payload')
        tx.signature = data.get('signature')
        tx.encryption_package = data.get('encryption_package')
        
        return tx
    
    def display(self, crypto_manager=None, show_encrypted=False):
        """
        Display transaction information
        
        Args:
            crypto_manager: CryptoManager to decrypt payload (optional)
            show_encrypted: Whether to show encrypted data
        """
        print(f"\n{'─'*50}")
        print(f"Transaction ID: {self.transaction_id}")
        print(f"From: {self.from_bank} → To: {self.to_bank}")
        print(f"Amount: {self.amount:,.0f} PKR")
        print(f"Timestamp: {self.timestamp}")
        print(f"Signed: {'✓' if self.signature else '✗'}")
        print(f"Encrypted: {'✓' if self.encrypted_payload else '✗'}")
        
        if show_encrypted and self.encrypted_payload:
            print(f"Encrypted Payload: {self.encrypted_payload[:60]}...")
        
        if crypto_manager and self.encryption_package:
            try:
                decrypted = self.decrypt_payload(crypto_manager)
                print(f"Details: {decrypted.get('details', 'N/A')}")
            except:
                pass
        
        print(f"{'─'*50}")
    
    def __str__(self):
        """String representation"""
        return (f"Transaction({self.transaction_id}: {self.from_bank} → "
                f"{self.to_bank}, {self.amount} PKR)")
    
    def __repr__(self):
        return self.__str__()


class TransactionPool:
    """
    Holds pending transactions waiting to be included in a block
    """
    
    def __init__(self):
        """Initialize empty transaction pool"""
        self.pending_transactions = []
    
    def add_transaction(self, transaction):
        """
        Add transaction to pool
        
        Args:
            transaction: Transaction object
        """
        self.pending_transactions.append(transaction)
        print(f"✓ Added transaction {transaction.transaction_id} to pool")
    
    def get_transactions(self, count=None):
        """
        Get transactions from pool
        
        Args:
            count: Number of transactions to get (None = all)
            
        Returns:
            list: Transaction objects
        """
        if count is None:
            transactions = self.pending_transactions[:]
            self.pending_transactions = []
            return transactions
        else:
            transactions = self.pending_transactions[:count]
            self.pending_transactions = self.pending_transactions[count:]
            return transactions
    
    def size(self):
        """Get number of pending transactions"""
        return len(self.pending_transactions)
    
    def clear(self):
        """Clear all pending transactions"""
        self.pending_transactions = []
    
    def display(self):
        """Display all pending transactions"""
        print(f"\n{'='*60}")
        print(f"TRANSACTION POOL ({len(self.pending_transactions)} pending)")
        print(f"{'='*60}")
        
        if not self.pending_transactions:
            print("No pending transactions")
        else:
            for i, tx in enumerate(self.pending_transactions, 1):
                print(f"{i}. {tx}")
        
        print(f"{'='*60}")


# Testing the Transaction class
if __name__ == "__main__":
    print("=== Transaction Module Test ===\n")
    
    # Initialize crypto manager
    crypto = CryptoManager()
    
    # Generate keys if they don't exist
    try:
        crypto.load_private_key("StateBank")
    except:
        print("Generating test keys...")
        crypto.generate_rsa_keypair("StateBank")
        crypto.generate_rsa_keypair("CommercialBank")
        print()
    
    # 1. Create transaction
    print("1. Creating Transaction...")
    tx = Transaction(
        from_bank="StateBank",
        to_bank="CommercialBank",
        amount=250000,
        details="Q4 2024 settlement payment"
    )
    tx.display()
    
    # 2. Sign transaction
    print("\n2. Signing Transaction...")
    tx.sign_transaction(crypto)
    
    # 3. Verify signature
    print("\n3. Verifying Signature...")
    is_valid = tx.verify_signature(crypto)
    print(f"Signature Valid: {is_valid}")
    
    # 4. Encrypt payload
    print("\n4. Encrypting Payload...")
    tx.encrypt_payload(crypto)
    tx.display(show_encrypted=True)
    
    # 5. Decrypt payload
    print("\n5. Decrypting Payload...")
    decrypted = tx.decrypt_payload(crypto)
    print(f"Decrypted Data: {json.dumps(decrypted, indent=2)}")
    
    # 6. Test transaction pool
    print("\n6. Testing Transaction Pool...")
    pool = TransactionPool()
    pool.add_transaction(tx)
    
    tx2 = Transaction("CommercialBank", "StateBank", 100000, "Return payment")
    tx2.sign_transaction(crypto)
    tx2.encrypt_payload(crypto)
    pool.add_transaction(tx2)
    
    pool.display()
    
    print("\n✓ Transaction module test complete!")
