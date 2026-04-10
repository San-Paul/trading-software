from eth_account import Account
from eth_account.messages import encode_defunct, encode_typed_data
from eth_account.datastructures import SignedMessage, SignedTransaction
from typing import Tuple
import os

class WalletManager:
    """
    Manages wallet operations: key loading, signing, verification.

    Keys can be loaded from:
    - Environment variable
    - Encrypted keyfile (optional stretch goal)

    CRITICAL: Private key must never appear in logs, errors, or string representations.
    """

    def __init__(self, private_key: str):
        """
        Initialize the wallet. The private key is kept strictly internally.
        We catch initialization errors specifically so a malformed key 
        isn't accidentally dumped into a stack trace.
        """
        try:
            # We store the Account object rather than the raw string to minimize exposure
            self._account = Account.from_key(private_key)
        except Exception:
            # Raise a generic error so the actual key string isn't logged in the traceback
            raise ValueError("Failed to load account. Invalid private key format.") from None
        
    @classmethod
    def from_env(cls, env_var: str = "PRIVATE_KEY") -> "WalletManager":
        """Load private key from environment variable."""
        """Load private key from environment variable."""
        private_key = os.getenv(env_var)
        if not private_key:
            raise ValueError(f"Security Error: Environment variable '{env_var}' is not set or empty.")
        
        return cls(private_key)

    @classmethod
    def generate(cls) -> Tuple["WalletManager", str]:
        """Generate a new random wallet. Returns manager + displays private key ONCE."""
        new_account = Account.create()
        private_key_hex = new_account.key.hex()
        
        return cls(private_key_hex), private_key_hex

    @property
    def address(self) -> str:
        """Returns checksummed address."""
        return self._account.address

    def sign_message(self, message: str) -> SignedMessage:
        """Sign an arbitrary message (with EIP-191 prefix)."""
        if not message:
            raise ValueError("Cannot sign an empty message.")
        
        signable_message = encode_defunct(text=message)
        return Account.sign_message(signable_message, private_key=self._account.key)

    def sign_typed_data(self, domain: dict, types: dict, value: dict) -> SignedMessage:
        """Sign EIP-712 typed data (used by many DeFi protocols)."""

        if not isinstance(domain, dict) or not isinstance(types, dict) or not isinstance(value, dict):
            raise TypeError("EIP-712 components (domain, types, value) must be dictionaries.")
        
        # Ensure 'types' isn't empty as it defines the schema
        if not types:
            raise ValueError("EIP-712 'types' cannot be empty.")
        
        signable_message = encode_typed_data(
            domain_data=domain,
            message_types=types,
            message_data=value
        )
        return Account.sign_message(signable_message, private_key=self._account.key)

    def sign_transaction(self, tx: dict) -> SignedTransaction:
        """Sign a transaction dict."""
        if not isinstance(tx, dict) or not tx:
            raise ValueError("Transaction must be a non-empty dictionary.")
        
        return Account.sign_transaction(tx, private_key=self._account.key)

    def __repr__(self) -> str:
        """MUST NOT expose private key."""
        return f"WalletManager(address={self.address})"
    

