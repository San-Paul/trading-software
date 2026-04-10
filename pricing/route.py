from core.basetypes import Address, Token, TokenAmount
from uniswapv2pair import UniswapV2Pair

class Route:
    """Represents a swap route through one or more pools."""

    def __init__(self, pools: list[UniswapV2Pair], path: list[Token]):
        self.pools = pools
        self.path = path  # token_in → intermediate... → token_out

    @property
    def num_hops(self) -> int:
        return len(self.pools)

    def get_output(self, amount_in: int) -> int:
        """Simulate full route, return final output."""
        ...

    def get_intermediate_amounts(self, amount_in: int) -> list[int]:
        """Return amount at each step: [input, after_hop1, after_hop2, ...]"""
        ...

    def estimate_gas(self) -> int:
        """Estimate gas: ~150k base + ~100k per hop."""
        ...

