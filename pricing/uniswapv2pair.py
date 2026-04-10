from core.basetypes import Address, Token, TokenAmount
from chain.client import ChainClient
from decimal import Decimal, ROUND_UP, getcontext

class UniswapV2Pair:
    """
    Represents a Uniswap V2 liquidity pair.
    All math uses integers only — no floats anywhere.
    """

    def __init__(
        self,
        address: Address,
        token0: Token,
        token1: Token,
        reserve0: int,
        reserve1: int,
        fee_bps: int = 30  # 0.30% = 30 basis points
    ):
        if token0 == token1:
            raise ValueError("Tokens must be different")

        if reserve0 < 0 or reserve1 < 0:
            raise ValueError("Reserves must be non-negative")
        
        self.address = address
        self.token0 = token0
        self.token1 = token1
        self.reserve0 = reserve0
        self.reserve1 = reserve1
        self.fee_bps = fee_bps


    # -------------------------
    # INTERNAL HELPERS
    # -------------------------

    def _get_reserves(self, token_in: Token):
        if token_in == self.token0:
            return self.reserve0, self.reserve1
        elif token_in == self.token1:
            return self.reserve1, self.reserve0
        else:
            raise ValueError("Token not in pair")
        
    def _get_tokens(self, token_in: Token):
        if token_in == self.token0:
            return self.token0, self.token1
        elif token_in == self.token1:
            return self.token1, self.token0
        else:
            raise ValueError("Token not in pair")

    def get_amount_out(self, amount_in: int, token_in: Token) -> int:
        """
        Calculate output amount for a given input.
        Must match Solidity exactly:

        """

        if amount_in <= 0:
            raise ValueError("amount_in must be positive")

        reserve_in, reserve_out = self._get_reserves(token_in)

        if reserve_in == 0 or reserve_out == 0:
            raise ValueError("Insufficient liquidity")
        
        reserve_in, reserve_out = self._get_reserves(token_in)
        amount_in_with_fee = amount_in * (10000 - self.fee_bps)
        numerator = amount_in_with_fee * reserve_out
        denominator = reserve_in * 10000 + amount_in_with_fee
        amount_out = numerator // denominator

        return amount_out

    def get_amount_in(self, amount_out: int, token_out: Token) -> int:
        """
        Calculate required input for desired output.
        (Inverse of get_amount_out)
        """

        if amount_out <= 0:
            raise ValueError("amount_out must be positive")

        if token_out == self.token0:
            reserve_out = self.reserve0
            reserve_in = self.reserve1
        elif token_out == self.token1:
            reserve_out = self.reserve1
            reserve_in = self.reserve0
        else:
            raise ValueError("Token not in pair")

        if amount_out >= reserve_out:
            raise ValueError("Insufficient liquidity")

        numerator = amount_out * reserve_in * 10000
        denominator = (reserve_out - amount_out) * (10000 - self.fee_bps)
        amount_in = numerator // denominator + 1

        return amount_in

    def get_spot_price(self, token_in: Token) -> Decimal:
        """
        Returns spot price (for display only, not calculations).
        """
        reserve_in, reserve_out = self._get_reserves(token_in)

        return Decimal(reserve_out) // Decimal(reserve_in) + 1

    def get_execution_price(self, amount_in: int, token_in: Token) -> Decimal:
        """
        Returns actual execution price for given trade size.
        """
        amount_out = self.get_amount_out(amount_in, token_in)

        return Decimal(amount_out) // Decimal(amount_in) + 1

    def get_price_impact(self, amount_in: int, token_in: Token) -> Decimal:
        """
        Returns price impact as a decimal (0.01 = 1%).
        """
        spot_price = self.get_spot_price(token_in)
        execution_price = self.get_execution_price(amount_in, token_in)

        impact = (execution_price - spot_price) * 100 / (spot_price * 100)
        
        precision = Decimal(1).scaleb(-2)

        return impact.quantize(precision, rounding=ROUND_UP)

    def simulate_swap(self, amount_in: int, token_in: Token) -> "UniswapV2Pair":
        """
        Returns a NEW pair with updated reserves after the swap.
        (Useful for multi-hop simulation)
        """

        amount_out = self.get_amount_out(amount_in, token_in)

        if token_in == self.token0:
            new_reserve0 = self.reserve0 + amount_in
            new_reserve1 = self.reserve1 - amount_out
        elif token_in == self.token1:
            new_reserve0 = self.reserve0 - amount_out
            new_reserve1 = self.reserve1 + amount_in
        else:
            raise ValueError("token_in not in pair")

        return UniswapV2Pair(
            address=self.address,
            token0=self.token0,
            token1=self.token1,
            reserve0=new_reserve0,
            reserve1=new_reserve1,
            fee_bps=self.fee_bps
        )

    @classmethod
    def from_chain(cls, address: Address, client: ChainClient) -> "UniswapV2Pair":
        """
        Fetch pair data from on-chain.
        """
        ...




