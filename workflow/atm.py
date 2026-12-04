"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Plan without mutation, backtracking when greedy selection fails."""
        if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
            raise ValueError("amount must be a non-negative integer")
        if amount == 0:
            return {}
        maximum = min(self.count, amount // self.denomination)
        for count in range(maximum, -1, -1):
            remaining = amount - count * self.denomination
            if remaining == 0:
                return {self.denomination: count} if count else {}
            if self.next is None:
                continue
            try:
                tail = self.next.plan(remaining)
            except CannotDispenseError:
                continue
            return ({self.denomination: count} if count else {}) | tail
        raise CannotDispenseError(f"Cannot dispense {amount} with available notes")


class ATM:
    """A descending chain of trays with atomic, all-or-nothing withdrawals."""

    def __init__(self, cash: dict[int, int]):
        self.trays = [Tray(denomination, cash[denomination]) for denomination in sorted(cash, reverse=True)]
        for current, following in zip(self.trays, self.trays[1:]):
            current.set_next(following)

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self.trays)

    def notes(self) -> dict[int, int]:
        return {tray.denomination: tray.count for tray in self.trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("amount must be a positive integer")
        if amount > self.balance:
            raise InsufficientFundsError(f"Requested {amount}, available {self.balance}")
        plan = self.trays[0].plan(amount)
        for tray in self.trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan
