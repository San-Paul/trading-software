def test_direct_vs_multihop():
    """Sometimes multi-hop is better despite gas"""
    # Setup pools where SHIB→ETH→USDC beats SHIB→USDC
    ...

def test_gas_makes_direct_better():
    """At high gas prices, fewer hops win"""
    # Same pools, but high gas price flips the winner
    ...

def test_no_route_exists():
    """Handle disconnected tokens gracefully"""
    ...

def test_route_output_matches_sequential_swaps():
    """Route simulation equals doing swaps one by one"""
    ...



    