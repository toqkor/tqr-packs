"""Lab 03: Pure-stdlib StateFuzz deterministic invariant testing lab."""

from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass(slots=True)
class BoundedLedger:
    """Deterministic state machine enforcing non-negative balance and conservation invariants."""

    capacity: int = 100
    balance: int = 0
    history: list[int] = field(default_factory=list)

    def deposit(self, amount: int) -> bool:
        if amount <= 0 or self.balance + amount > self.capacity:
            return False
        self.balance += amount
        self.history.append(amount)
        return True

    def withdraw(self, amount: int) -> bool:
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        self.history.append(-amount)
        return True

    def check_invariants(self) -> None:
        assert 0 <= self.balance <= self.capacity
        assert self.balance == sum(self.history)


def main() -> int:
    rng = random.Random(20261226)
    ledger = BoundedLedger(capacity=500)
    for _ in range(500):
        op = rng.choice(("deposit", "withdraw"))
        amt = rng.randint(-5, 120)
        if op == "deposit":
            ledger.deposit(amt)
        else:
            ledger.withdraw(amt)
        ledger.check_invariants()
    print("lab03_statefuzz_invariants: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
