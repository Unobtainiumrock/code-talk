from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    """An amount in minor units (cents). Never a float."""

    amount: int
    currency: str

    def __sub__(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError(f"currency mismatch: {self.currency} vs {other.currency}")
        return Money(self.amount - other.amount, self.currency)

    def pct(self, basis_points: int) -> "Money":
        """Take a share, rounding half to even so repeated splits do not drift."""
        quotient, remainder = divmod(self.amount * basis_points, 10_000)
        if remainder * 2 > 10_000 or (remainder * 2 == 10_000 and quotient % 2):
            quotient += 1
        return Money(quotient, self.currency)
