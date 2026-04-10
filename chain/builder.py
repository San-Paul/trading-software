class TransactionBuilder:
    """
    Fluent builder for transactions.

    Usage:
        tx = (TransactionBuilder(client, wallet)
            .to(recipient)
            .value(TokenAmount.from_human("0.1", 18))
            .data(calldata)
            .with_gas_estimate()
            .with_gas_price("high")
            .build())
    """

    def __init__(self, client: ChainClient, wallet: WalletManager):

        self.client = ChainClient
        self.wallet = WalletManager

    def to(self, address: Address) -> "TransactionBuilder":
        ...

    def value(self, amount: TokenAmount) -> "TransactionBuilder":
        ...

    def data(self, calldata: bytes) -> "TransactionBuilder":
        ...

    def nonce(self, nonce: int) -> "TransactionBuilder":
        """Explicit nonce (for replacement or batch)."""
        ...

    def gas_limit(self, limit: int) -> "TransactionBuilder":
        ...

    def with_gas_estimate(self, buffer: float = 1.2) -> "TransactionBuilder":
        """Estimate gas and set limit with buffer."""
        ...

    def with_gas_price(self, priority: str = "medium") -> "TransactionBuilder":
        """Set gas price based on current network conditions."""
        ...

    def build(self) -> TransactionRequest:
        """Validate and return transaction request."""
        ...

    def build_and_sign(self) -> SignedTransaction:
        """Build, sign, and return ready-to-send transaction."""
        ...

    def send(self) -> str:
        """Build, sign, send, return tx hash."""
        ...

    def send_and_wait(self, timeout: int = 120) -> TransactionReceipt:
        """Build, sign, send, wait for confirmation."""
        ...


        