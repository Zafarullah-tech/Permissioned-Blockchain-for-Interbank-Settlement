"""
Improved Network Module with Authentication & Authorization
Implements proper permissioned blockchain with user management
"""

from datetime import datetime
from encryption import CryptoManager
from blockchain import Blockchain
from transaction import Transaction, TransactionPool
import hashlib
import json
import os


class BankUser:
    """
    Represents a registered bank user with credentials
    """
    def __init__(self, username, password_hash, bank_name, role="bank"):
        self.username = username
        self.password_hash = password_hash
        self.bank_name = bank_name
        self.role = role  # "authority" or "bank"
        self.created_at = datetime.now().isoformat()
        self.is_active = True
    
    def to_dict(self):
        return {
            'username': self.username,
            'password_hash': self.password_hash,
            'bank_name': self.bank_name,
            'role': self.role,
            'created_at': self.created_at,
            'is_active': self.is_active
        }


class AuthenticatedNetwork:
    """
    Permissioned Network with Authentication & Authorization
    
    Features:
    - User registration with passwords
    - Login authentication
    - Role-based access control
    - Authority-only block validation
    - User management by CentralBank
    """
    
    def __init__(self):
        """Initialize authenticated network"""
        self.blockchain = None
        self.crypto = CryptoManager()
        self.authority_node = None
        
        # User management
        self.users = {}  # {username: BankUser}
        self.authorized_nodes = {}  # {bank_name: public_key}
        
        # Transaction pool
        self.transaction_pool = TransactionPool()
        
        # User database file
        self.users_file = "users_db.json"
        
        # Load existing users
        self._load_users()
        
        print(f"✓ Authenticated Network initialized")
    
    # ========== USER MANAGEMENT ==========
    
    def _hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _load_users(self):
        """Load users from file"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                    for username, user_data in data.items():
                        user = BankUser(
                            username=user_data['username'],
                            password_hash=user_data['password_hash'],
                            bank_name=user_data['bank_name'],
                            role=user_data['role']
                        )
                        user.created_at = user_data['created_at']
                        user.is_active = user_data['is_active']
                        self.users[username] = user
                print(f"✓ Loaded {len(self.users)} users from database")
            except Exception as e:
                print(f"⚠ Could not load users: {e}")
    
    def _save_users(self):
        """Save users to file"""
        data = {username: user.to_dict() for username, user in self.users.items()}
        with open(self.users_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def register_authority(self, bank_name, username, password):
        """
        Register the central authority (CentralBank)
        This should be called FIRST and ONLY ONCE
        
        Args:
            bank_name: Name of central bank
            username: Login username
            password: Login password
            
        Returns:
            tuple: (success, message)
        """
        # Check if authority already exists
        if self.authority_node is not None:
            return False, "Authority already registered"
        
        # Check if username exists
        if username in self.users:
            return False, "Username already exists"
        
        # Initialize blockchain
        self.blockchain = Blockchain(authority_node=bank_name)
        self.authority_node = bank_name
        
        # Generate RSA keys
        try:
            self.crypto.generate_rsa_keypair(bank_name)
            public_key = self.crypto.load_public_key(bank_name)
            self.authorized_nodes[bank_name] = public_key.export_key().decode()
        except Exception as e:
            return False, f"Key generation failed: {e}"
        
        # Create authority user
        password_hash = self._hash_password(password)
        user = BankUser(username, password_hash, bank_name, role="authority")
        self.users[username] = user
        
        # Save to database
        self._save_users()
        
        self.blockchain.log(f"Authority registered: {bank_name} (username: {username})")
        
        return True, f"Authority {bank_name} registered successfully"
    
    def register_bank(self, bank_name, username, password, registered_by):
        """
        Register a new bank (ONLY by authority)
        
        Args:
            bank_name: Name of bank
            username: Login username for this bank
            password: Login password for this bank
            registered_by: Username of who is registering (must be authority)
            
        Returns:
            tuple: (success, message)
        """
        # Verify the person registering is authority
        if registered_by not in self.users:
            return False, "Unauthorized: User not found"
        
        if self.users[registered_by].role != "authority":
            return False, "Unauthorized: Only CentralBank can register banks"
        
        # Check if username already exists
        if username in self.users:
            return False, "Username already exists"
        
        # Check if bank already registered
        if bank_name in self.authorized_nodes:
            return False, f"{bank_name} already registered"
        
        # Generate RSA keys
        try:
            self.crypto.generate_rsa_keypair(bank_name)
            public_key = self.crypto.load_public_key(bank_name)
            self.authorized_nodes[bank_name] = public_key.export_key().decode()
        except Exception as e:
            return False, f"Key generation failed: {e}"
        
        # Create bank user
        password_hash = self._hash_password(password)
        user = BankUser(username, password_hash, bank_name, role="bank")
        self.users[username] = user
        
        # Save to database
        self._save_users()
        
        self.blockchain.log(f"Bank registered: {bank_name} (username: {username}) by {registered_by}")
        
        return True, f"Bank {bank_name} registered successfully. Username: {username}"
    
    def authenticate(self, username, password):
        """
        Authenticate user login
        
        Args:
            username: Login username
            password: Login password
            
        Returns:
            tuple: (success, user_data or error_message)
        """
        # Check if user exists
        if username not in self.users:
            return False, "Invalid username or password"
        
        user = self.users[username]
        
        # Check if user is active
        if not user.is_active:
            return False, "Account is deactivated"
        
        # Verify password
        password_hash = self._hash_password(password)
        if password_hash != user.password_hash:
            return False, "Invalid username or password"
        
        # Return user info
        user_data = {
            'username': user.username,
            'bank_name': user.bank_name,
            'role': user.role
        }
        
        return True, user_data
    
    def get_all_banks(self):
        """Get list of all registered banks (for authority view)"""
        banks = []
        for username, user in self.users.items():
            banks.append({
                'username': username,
                'bank_name': user.bank_name,
                'role': user.role,
                'created_at': user.created_at,
                'is_active': user.is_active
            })
        return banks
    
    def deactivate_bank(self, bank_name, deactivated_by):
        """
        Deactivate a bank (ONLY by authority)
        
        Args:
            bank_name: Bank to deactivate
            deactivated_by: Username of authority
            
        Returns:
            tuple: (success, message)
        """
        if deactivated_by not in self.users:
            return False, "Unauthorized"
        
        if self.users[deactivated_by].role != "authority":
            return False, "Only authority can deactivate banks"
        
        # Find user with this bank name
        for username, user in self.users.items():
            if user.bank_name == bank_name:
                user.is_active = False
                self._save_users()
                self.blockchain.log(f"Bank deactivated: {bank_name} by {deactivated_by}")
                return True, f"{bank_name} deactivated successfully"
        
        return False, "Bank not found"
    
    # ========== TRANSACTION MANAGEMENT ==========
    
    def submit_transaction(self, from_bank, to_bank, amount, details=""):
        """
        Submit transaction (banks can only submit from their own account)
        
        Args:
            from_bank: Sender bank
            to_bank: Receiver bank
            amount: Amount
            details: Transaction details
            
        Returns:
            Transaction object or None
        """
        # Check if both banks are authorized
        if from_bank not in self.authorized_nodes:
            print(f"✗ {from_bank} is not authorized")
            return None
        
        if to_bank not in self.authorized_nodes:
            print(f"✗ {to_bank} is not authorized")
            return None
        
        # Create transaction
        tx = Transaction(from_bank, to_bank, amount, details)
        
        # Sign transaction
        try:
            tx.sign_transaction(self.crypto)
        except Exception as e:
            print(f"✗ Transaction signing failed: {e}")
            return None
        
        # Verify signature
        if not tx.verify_signature(self.crypto):
            print(f"✗ Signature verification failed")
            return None
        
        # Encrypt payload
        tx.encrypt_payload(self.crypto)
        
        # Add to pool
        self.transaction_pool.add_transaction(tx)
        
        self.blockchain.log(f"Transaction submitted: {tx.transaction_id} "
                          f"({from_bank} → {to_bank}, {amount} PKR)")
        
        return tx
    
    # ========== BLOCK MANAGEMENT (AUTHORITY ONLY) ==========
    
    def propose_block(self, proposer_username, num_transactions=None):
        """
        Propose a block (anyone can propose)
        
        Args:
            proposer_username: Username of proposer
            num_transactions: Number of transactions
            
        Returns:
            dict: Block proposal or None
        """
        if proposer_username not in self.users:
            print(f"✗ User not found")
            return None
        
        user = self.users[proposer_username]
        proposer_bank = user.bank_name
        
        # Get transactions
        transactions = self.transaction_pool.get_transactions(num_transactions)
        
        if not transactions:
            print(f"✗ No transactions available")
            return None
        
        # Convert to dict
        tx_dicts = [tx.to_dict() for tx in transactions]
        
        # Create proposal
        proposal = {
            'proposer': proposer_bank,
            'proposer_username': proposer_username,
            'transactions': tx_dicts,
            'transaction_count': len(tx_dicts),
            'timestamp': datetime.now().isoformat()
        }
        
        self.blockchain.log(f"Block proposed by {proposer_bank} "
                          f"with {len(tx_dicts)} transactions")
        
        return proposal
    
    def validate_block(self, proposal, validator_username):
        """
        Validate and add block (ONLY AUTHORITY CAN DO THIS)
        
        Args:
            proposal: Block proposal
            validator_username: Username of validator
            
        Returns:
            Block or None
        """
        # CRITICAL: Only authority can validate
        if validator_username not in self.users:
            print(f"✗ Validator not found")
            return None
        
        validator = self.users[validator_username]
        
        if validator.role != "authority":
            print(f"✗ UNAUTHORIZED: Only {self.authority_node} can validate blocks")
            return None
        
        validator_bank = validator.bank_name
        
        # Sign the block
        try:
            private_key = self.crypto.load_private_key(validator_bank)
            signature = self.crypto.sign_data(proposal, private_key)
            
            # Add block
            block = self.blockchain.add_block(
                transactions=proposal['transactions'],
                authority_signature=signature
            )
            
            self.blockchain.log(f"Block #{block.index} validated by {validator_bank}")
            
            return block
            
        except Exception as e:
            print(f"✗ Block validation failed: {e}")
            return None
    
    # ========== NETWORK STATUS ==========
    
    def get_network_status(self):
        """Get network status"""
        return {
            'authority_node': self.authority_node,
            'total_users': len(self.users),
            'total_banks': len(self.authorized_nodes),
            'blockchain_length': self.blockchain.get_chain_length() if self.blockchain else 0,
            'pending_transactions': self.transaction_pool.size(),
            'chain_valid': self.blockchain.verify_chain_integrity()[0] if self.blockchain else True
        }
    
    def is_authority(self, username):
        """Check if user is authority"""
        if username in self.users:
            return self.users[username].role == "authority"
        return False


# Testing
if __name__ == "__main__":
    print("=== Authenticated Network Test ===\n")
    
    network = AuthenticatedNetwork()
    
    # 1. Register Authority
    print("1. Registering Authority...")
    success, msg = network.register_authority("CentralBank", "central_admin", "admin123")
    print(f"   {msg}\n")
    
    # 2. Test Authority Login
    print("2. Testing Authority Login...")
    success, result = network.authenticate("central_admin", "admin123")
    if success:
        print(f"   ✓ Login successful: {result}\n")
    
    # 3. Register Banks (by Authority)
    print("3. Registering Banks...")
    network.register_bank("StateBank", "statebank", "state123", "central_admin")
    network.register_bank("CommercialBank", "commercial", "comm123", "central_admin")
    print()
    
    # 4. Test Bank Login
    print("4. Testing Bank Login...")
    success, result = network.authenticate("statebank", "state123")
    if success:
        print(f"   ✓ Login successful: {result}\n")
    
    # 5. Test Unauthorized Registration
    print("5. Testing Unauthorized Registration...")
    success, msg = network.register_bank("HackerBank", "hacker", "hack123", "statebank")
    print(f"   {msg}\n")
    
    # 6. Submit Transactions
    print("6. Submitting Transactions...")
    network.submit_transaction("StateBank", "CommercialBank", 500000, "Settlement")
    print()
    
    # 7. Propose Block
    print("7. Proposing Block...")
    proposal = network.propose_block("statebank")
    print()
    
    # 8. Test Unauthorized Validation
    print("8. Testing Unauthorized Block Validation...")
    block = network.validate_block(proposal, "statebank")
    if not block:
        print("   ✓ Correctly rejected non-authority validation\n")
    
    # 9. Authorized Validation
    print("9. Authority Validating Block...")
    block = network.validate_block(proposal, "central_admin")
    if block:
        print(f"   ✓ Block #{block.index} validated by authority\n")
    
    print("✓ Authentication test complete!")
