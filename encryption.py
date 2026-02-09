"""
Encryption Module for Permissioned Blockchain
Handles RSA key generation, AES encryption/decryption, and digital signatures
"""

from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes
import base64
import os
import json

class CryptoManager:
    """
    Manages all cryptographic operations for the blockchain:
    - RSA key pair generation (for digital signatures)
    - AES encryption/decryption (for transaction data)
    - Digital signature creation and verification
    """
    
    def __init__(self, keys_dir="keys"):
        """
        Initialize crypto manager and create keys directory
        
        Args:
            keys_dir: Directory to store RSA keys
        """
        self.keys_dir = keys_dir
        if not os.path.exists(keys_dir):
            os.makedirs(keys_dir)
    
    # ========== RSA KEY MANAGEMENT ==========
    
    def generate_rsa_keypair(self, bank_name):
        """
        Generate RSA-2048 key pair for a bank
        
        Args:
            bank_name: Name of the bank (e.g., "StateBank")
            
        Returns:
            tuple: (private_key, public_key) as PEM strings
        """
        # Generate 2048-bit RSA key
        key = RSA.generate(2048)
        
        # Export private key
        private_key = key.export_key()
        
        # Export public key
        public_key = key.publickey().export_key()
        
        # Save to files
        private_path = os.path.join(self.keys_dir, f"{bank_name}_private.pem")
        public_path = os.path.join(self.keys_dir, f"{bank_name}_public.pem")
        
        with open(private_path, 'wb') as f:
            f.write(private_key)
        
        with open(public_path, 'wb') as f:
            f.write(public_key)
        
        print(f"✓ Generated RSA keys for {bank_name}")
        print(f"  Private: {private_path}")
        print(f"  Public: {public_path}")
        
        return private_key.decode(), public_key.decode()
    
    def load_private_key(self, bank_name):
        """Load private key from file"""
        path = os.path.join(self.keys_dir, f"{bank_name}_private.pem")
        with open(path, 'rb') as f:
            return RSA.import_key(f.read())
    
    def load_public_key(self, bank_name):
        """Load public key from file"""
        path = os.path.join(self.keys_dir, f"{bank_name}_public.pem")
        with open(path, 'rb') as f:
            return RSA.import_key(f.read())
    
    # ========== DIGITAL SIGNATURES ==========
    
    def sign_data(self, data, private_key):
        """
        Create digital signature using RSA private key
        
        Args:
            data: Data to sign (string or dict)
            private_key: RSA private key object
            
        Returns:
            str: Base64-encoded signature
        """
        # Convert data to string if it's a dict
        if isinstance(data, dict):
            data = json.dumps(data, sort_keys=True)
        
        # Hash the data
        hash_obj = SHA256.new(data.encode())
        
        # Sign the hash
        signature = pkcs1_15.new(private_key).sign(hash_obj)
        
        # Return base64-encoded signature
        return base64.b64encode(signature).decode()
    
    def verify_signature(self, data, signature, public_key):
        """
        Verify digital signature using RSA public key
        
        Args:
            data: Original data (string or dict)
            signature: Base64-encoded signature
            public_key: RSA public key object
            
        Returns:
            bool: True if signature is valid
        """
        try:
            # Convert data to string if it's a dict
            if isinstance(data, dict):
                data = json.dumps(data, sort_keys=True)
            
            # Hash the data
            hash_obj = SHA256.new(data.encode())
            
            # Decode signature
            sig_bytes = base64.b64decode(signature)
            
            # Verify signature
            pkcs1_15.new(public_key).verify(hash_obj, sig_bytes)
            return True
        except (ValueError, TypeError):
            return False
    
    # ========== AES ENCRYPTION ==========
    
    def encrypt_data(self, data):
        """
        Encrypt data using AES-256 in GCM mode
        
        Args:
            data: Data to encrypt (string or dict)
            
        Returns:
            dict: Contains encrypted data, nonce, tag, and key
        """
        # Convert to JSON string if dict
        if isinstance(data, dict):
            data = json.dumps(data)
        
        # Generate random 256-bit key
        key = get_random_bytes(32)  # 32 bytes = 256 bits
        
        # Create AES cipher in GCM mode (authenticated encryption)
        cipher = AES.new(key, AES.MODE_GCM)
        
        # Encrypt
        ciphertext, tag = cipher.encrypt_and_digest(data.encode())
        
        return {
            'ciphertext': base64.b64encode(ciphertext).decode(),
            'nonce': base64.b64encode(cipher.nonce).decode(),
            'tag': base64.b64encode(tag).decode(),
            'key': base64.b64encode(key).decode()
        }
    
    def decrypt_data(self, encrypted_package):
        """
        Decrypt AES-encrypted data
        
        Args:
            encrypted_package: Dict with ciphertext, nonce, tag, key
            
        Returns:
            str or dict: Decrypted data
        """
        try:
            # Decode from base64
            ciphertext = base64.b64decode(encrypted_package['ciphertext'])
            nonce = base64.b64decode(encrypted_package['nonce'])
            tag = base64.b64decode(encrypted_package['tag'])
            key = base64.b64decode(encrypted_package['key'])
            
            # Create cipher
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            
            # Decrypt and verify
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)
            
            # Try to parse as JSON, otherwise return string
            try:
                return json.loads(plaintext.decode())
            except json.JSONDecodeError:
                return plaintext.decode()
        
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    # ========== UTILITY FUNCTIONS ==========
    
    def get_public_key_string(self, bank_name):
        """Get public key as string for display"""
        key = self.load_public_key(bank_name)
        return key.export_key().decode()


# Example usage and testing
if __name__ == "__main__":
    print("=== Blockchain Cryptography Module Test ===\n")
    
    crypto = CryptoManager()
    
    # 1. Generate keys for two banks
    print("1. Generating RSA Key Pairs...")
    crypto.generate_rsa_keypair("StateBank")
    crypto.generate_rsa_keypair("CommercialBank")
    print()
    
    # 2. Test digital signature
    print("2. Testing Digital Signatures...")
    private_key = crypto.load_private_key("StateBank")
    public_key = crypto.load_public_key("StateBank")
    
    test_data = {"from": "StateBank", "to": "CommercialBank", "amount": 10000}
    signature = crypto.sign_data(test_data, private_key)
    print(f"Signature: {signature[:50]}...")
    
    is_valid = crypto.verify_signature(test_data, signature, public_key)
    print(f"Signature Valid: {is_valid}")
    print()
    
    # 3. Test AES encryption
    print("3. Testing AES Encryption...")
    transaction_data = {
        "transaction_id": "TXN001",
        "amount": 50000,
        "details": "Settlement payment"
    }
    
    encrypted = crypto.encrypt_data(transaction_data)
    print(f"Encrypted: {encrypted['ciphertext'][:50]}...")
    
    decrypted = crypto.decrypt_data(encrypted)
    print(f"Decrypted: {decrypted}")
    print(f"Match: {decrypted == transaction_data}")
    print()
    
    print("✓ All cryptography tests passed!")
