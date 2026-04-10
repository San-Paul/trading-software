from pricing.uniswapv2pair import UniswapV2Pair

def test_get_amount_out_basic():
    """1000 ETH / 2M USDC pool, buy 1 ETH worth"""
    pair = UniswapV2Pair(
        reserve0=1000 * 10**18,    # 1000 ETH
        reserve1=2_000_000 * 10**6, # 2M USDC
        ...
    )

    usdc_in = 2000 * 10**6  # 2000 USDC
    eth_out = pair.get_amount_out(usdc_in, USDC)

    # Should get slightly less than 1 ETH due to fee + impact
    assert eth_out < 1 * 10**18
    assert eth_out > 0.99 * 10**18

def test_get_amount_out_matches_solidity():
    """Compare against known on-chain result"""
    # Use a real historical swap and verify we get same output
    ...

def test_integer_math_no_floats():
    """Verify no floating point used"""
    # Large numbers that would lose precision with float
    pair = UniswapV2Pair(
        reserve0=10**30,  # Huge reserve
        reserve1=10**30,
        ...
    )
    # Should not raise or lose precision
    out = pair.get_amount_out(10**25, token0)
    assert isinstance(out, int)

def test_swap_is_immutable():
    """simulate_swap doesn't modify original"""
    original_reserve = pair.reserve0
    new_pair = pair.simulate_swap(amount, token)
    assert pair.reserve0 == original_reserve
    assert new_pair.reserve0 != original_reserve



