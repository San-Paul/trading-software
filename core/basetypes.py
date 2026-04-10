from dataclasses import dataclass
from typing import Optional
from decimal import Decimal, ROUND_DOWN, getcontext
from eth_utils import is_address, to_checksum_address

@dataclass(frozen=True)
class Address:
    """Ethereum address with validation and checksumming."""
    value: str

    def __post_init__(self):
        # Validate and convert to checksum
        if not isinstance(self.value, str):
            raise TypeError("Address must be a string")

        if not is_address(self.value):
            raise ValueError(f"Invalid Ethereum address: {self.value}")

        checksum = to_checksum_address(self.value)

        object.__setattr__(self, "value", checksum)


    @classmethod
    def from_string(cls, s: str) -> "Address":
        return cls(s)

    @property
    def checksum(self) -> str:
        return self.value

    @property
    def lower(self) -> str:
        return self.value.lower()

    def __eq__(self, other) -> bool:
        # Case-insensitive comparison
        if not isinstance(other, Address):
            return NotImplemented
        return self.lower == other.lower


getcontext().prec = 78

@dataclass(frozen=True)
class TokenAmount:
    """
    Represents a token amount with proper decimal handling.

    Internally stores raw integer (wei-equivalent).
    Provides human-readable formatting.
    """
    raw: int  # Raw amount (e.g., wei)
    decimals: int  # Token decimals (e.g., 18 for ETH, 6 for USDC)
    symbol: Optional[str] = None

    @classmethod
    def from_human(cls, amount: str | Decimal, decimals: int, symbol: str = None) -> "TokenAmount":
        """Create from human-readable amount (e.g., '1.5' ETH)."""

        if isinstance(amount, str):
            amount = Decimal(amount)

        if not isinstance(amount, Decimal):
            raise TypeError("amount must be str or Decimal")

        multiplier = Decimal(10) ** decimals
        raw = int((amount * multiplier).to_integral_value(rounding=ROUND_DOWN))

        return cls(raw=raw, decimals=decimals, symbol=symbol)

    @property
    def human(self) -> Decimal:
        """Returns human-readable decimal."""
        return Decimal(self.raw) / (Decimal(10) ** self.decimals)

    def __add__(self, other: "TokenAmount") -> "TokenAmount":
        
        if not isinstance(other, TokenAmount):
            return NotImplemented

        if self.decimals != other.decimals:
            raise ValueError("Cannot add TokenAmounts with different decimals")

        if self.symbol != other.symbol:
            raise ValueError("Cannot add TokenAmounts with different symbols")

        return TokenAmount(
            raw=self.raw + other.raw,
            decimals=self.decimals,
            symbol=self.symbol
        )

    def __mul__(self, factor: int | Decimal) -> "TokenAmount":
        if isinstance(factor, int):
            new_raw = self.raw * factor
        elif isinstance(factor, Decimal):
            new_raw = int(Decimal(self.raw) * factor)
        else:
            raise TypeError("factor must be int or Decimal")

        return TokenAmount(
            raw=new_raw,
            decimals=self.decimals,
            symbol=self.symbol
        )

    def __str__(self) -> str:
        return f"{self.human}{self.symbol or ''}"


@dataclass(frozen=True, eq=False)
class Token:
    """
    Represents an ERC-20 token with its on-chain metadata.

    Identity is by address only — two Token instances at the same address
    are equal regardless of symbol/decimals (those are metadata, not identity).
    We use eq=False to override the dataclass-generated __eq__ and define our own.

    This type will be used extensively from Week 2 onward (AMM math, routing, etc.).
    """
    address: Address
    symbol: str
    decimals: int

    def __eq__(self, other) -> bool:
        if isinstance(other, Token):
            return self.address == other.address  # Delegates to Address.__eq__ (case-insensitive)
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self.address.lower)

    def __repr__(self) -> str:
        return f"Token({self.symbol},{self.address.checksum})"


@dataclass
class TransactionRequest:
    """A transaction ready to be signed."""
    to: Address
    value: TokenAmount
    data: bytes
    nonce: Optional[int] = None
    gas_limit: Optional[int] = None
    max_fee_per_gas: Optional[int] = None
    max_priority_fee: Optional[int] = None
    chain_id: int = 1

    def to_dict(self) -> dict:
        """Convert to web3-compatible dict."""
        ...


@dataclass
class TransactionReceipt:
    """Parsed transaction receipt."""
    tx_hash: str
    block_number: int
    status: bool  # True = success
    gas_used: int
    effective_gas_price: int
    logs: list

    @property
    def tx_fee(self) -> TokenAmount:
        """Returns transaction fee as TokenAmount."""
        ...

    @classmethod
    def from_web3(cls, receipt: dict) -> "TransactionReceipt":
        """Parse from web3 receipt dict."""
        ...


        