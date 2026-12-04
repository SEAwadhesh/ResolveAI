"""Deterministic policy engine - the single source of truth for money-moving decisions.

LLMs explain decisions; they never make them. Every rule here mirrors
knowledge/policies/*.md, and tests/test_policy_engine.py pins each one.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date

RETURN_WINDOWS = {"electronics": 7, "fashion": 15, "home": 10, "beauty": 7, "books": 10, "groceries": 0}
DAMAGE_WINDOW_DAYS = 30
GROCERY_DAMAGE_WINDOW_DAYS = 2
DELAY_CANCEL_DAYS = 7  # pending more than this many days past the promised date -> cancel for refund
LATE_COUPON_DAYS = 3
LATE_COUPON_VALUE = 200.0
MAX_DISCOUNT_PCT = {"Platinum": 20, "Gold": 15, "Silver": 10, "Bronze": 5}
OFFER_COOLDOWN_DAYS = 90
DAMAGE_REASONS = {"damaged", "defective", "wrong_item"}
REFUND_REASONS = DAMAGE_REASONS | {"change_of_mind", "delayed", "cancel"}


@dataclass
class RefundDecision:
    eligible: bool
    code: str
    explanation: str
    amount: float
    needs_approval: bool
    policy: str = "Returns and Refunds Policy"

    def to_dict(self) -> dict:
        return asdict(self)


def _days_between(earlier: str, today: date) -> int:
    return (today - date.fromisoformat(earlier)).days


def evaluate_refund(order: dict, reason: str, today: date, auto_limit: float, existing_refunds: int = 0) -> RefundDecision:
    """[RES-102] TODO - Decide refund eligibility exactly as knowledge/policies/returns_and_refunds.md says.

    Order of checks (tests/test_policy_engine.py pins every rule):
      existing refund -> "duplicate";  status cancelled/returned -> "already_closed";
      status placed -> eligible "not_shipped_cancel";
      shipped/out_for_delivery -> eligible "delayed_cancel" only if more than DELAY_CANCEL_DAYS past promised_on,
                                  else "in_transit";
      delivered + reason in DAMAGE_REASONS -> window 30 days (groceries 2) -> "damaged_within_window" /
                                  "damage_window_passed";
      delivered groceries (other reasons) -> "non_returnable";
      delivered -> RETURN_WINDOWS[category] -> "within_return_window" / "return_window_passed".
    Unknown reasons are treated as "change_of_mind". amount = order amount if eligible else 0.
    needs_approval = eligible and amount > auto_limit. Write a customer-friendly explanation for each code.
    """
    raise NotImplementedError("RES-102: implement evaluate_refund")


def late_delivery_coupon(order: dict, today: date) -> float:
    """[RES-102] TODO - Rs 200 (LATE_COUPON_VALUE) when the order was delivered - or is still pending today - more than
    LATE_COUPON_DAYS after promised_on. Placed and cancelled orders get 0.
    """
    raise NotImplementedError("RES-102: implement late_delivery_coupon")


def max_discount_pct(tier: str) -> int:
    return MAX_DISCOUNT_PCT.get(tier, 5)


def offer_allowed(last_offer_on: str | None, today: date) -> bool:
    """[RES-102] TODO - True if the customer never had an offer, or the last one is at least OFFER_COOLDOWN_DAYS old."""
    raise NotImplementedError("RES-102: implement offer_allowed")


def clamp_discount(requested_pct: float, tier: str) -> int:
    """[RES-102] TODO - Hard guardrail: round the requested discount and clamp it to [0, max_discount_pct(tier)]."""
    raise NotImplementedError("RES-102: implement clamp_discount")


def refund_timeline(payment_method: str) -> str:
    """Exact refund timeline from the Returns and Refunds Policy - quoted verbatim to customers."""
    if payment_method == "Cash on delivery":
        return "within 24 hours to your Zyrovo Wallet (or 5-7 business days to a bank account)"
    return "within 5-7 business days to your original payment method"
