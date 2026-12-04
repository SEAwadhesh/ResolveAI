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
    status = str(order.get("status", "")).strip().lower()
    reason = str(reason).strip().lower() if reason else ""
    if reason not in REFUND_REASONS:
        reason = "change_of_mind"

    amount = float(order.get("amount", 0))

    if existing_refunds:
        return RefundDecision(
            False,
            "duplicate",
            "A refund request has already been created for this order.",
            0.0,
            False,
        )

    if status in {"cancelled", "canceled", "returned"}:
        return RefundDecision(
            False,
            "already_closed",
            "This order is already cancelled or returned, so another refund cannot be created.",
            0.0,
            False,
        )

    def result(eligible: bool, code: str, explanation: str) -> RefundDecision:
        refund_amount = amount if eligible else 0.0
        return RefundDecision(
            eligible=eligible,
            code=code,
            explanation=explanation,
            amount=refund_amount,
            needs_approval=eligible and refund_amount > float(auto_limit),
        )

    if status == "placed":
        return result(
            True,
            "not_shipped_cancel",
            "This order has not shipped, so it can be cancelled with a full refund.",
        )

    if status in {"shipped", "out_for_delivery"}:
        promised_on = order.get("promised_on")
        try:
            days_late = (today - date.fromisoformat(promised_on)).days if promised_on else 0
        except (TypeError, ValueError):
            days_late = 0

        if days_late > DELAY_CANCEL_DAYS:
            return result(
                True,
                "delayed_cancel",
                "The order is more than 7 days past its promised delivery date,"
                "so it is eligible for cancellation and a full refund.",
            )
        return result(
            False,
            "in_transit",
            "The order is still in transit and cannot be cancelled until it is more than 7 days past the promised delivery date.",
        )

    if status == "delivered":
        delivered_on = order.get("delivered_on")
        try:
            days_since_delivery = (today - date.fromisoformat(delivered_on)).days if delivered_on else 0
        except (TypeError, ValueError):
            days_since_delivery = 0

        category = str(order.get("category", "")).strip().lower()
        if reason in DAMAGE_REASONS:
            window = GROCERY_DAMAGE_WINDOW_DAYS if category == "groceries" else DAMAGE_WINDOW_DAYS
            if delivered_on and days_since_delivery <= window:
                return result(
                    True,
                    "damaged_within_window",
                    f"This damaged, defective, or incorrect item is within the {window}-day damage report window.",
                )
            return result(
                False,
                "damage_window_passed",
                f"The damage report window of {window} days has passed.",
            )

        if category == "groceries":
            return result(
                False,
                "non_returnable",
                "Groceries are not returnable unless they are damaged or incorrect and reported within 2 days of delivery.",
            )

        window = RETURN_WINDOWS.get(category)
        if window is not None and delivered_on and days_since_delivery <= window:
            return result(
                True,
                "within_return_window",
                f"This item is within the {window}-day return window.",
            )
        if window is not None:
            return result(
                False,
                "return_window_passed",
                f"The {window}-day return window for this category has passed.",
            )

        return result(
            False,
            "return_window_passed",
            "The item is outside its return window.",
        )

    return result(
        False,
        "in_transit",
        "This order status is not eligible for the requested refund.",
    )


def late_delivery_coupon(order: dict, today: date) -> float:
    """[RES-102] TODO - Rs 200 (LATE_COUPON_VALUE) when the order was delivered - or is still pending today - more than
    LATE_COUPON_DAYS after promised_on. Placed and cancelled orders get 0.
    """
    status = str(order.get("status", "")).strip().lower()
    if status in {"placed", "cancelled", "canceled", "returned"}:
        return 0.0

    promised_on = order.get("promised_on")
    try:
        promised = date.fromisoformat(promised_on) if promised_on else None
    except (TypeError, ValueError):
        return 0.0
    if promised is None:
        return 0.0

    if status == "delivered":
        delivered_on = order.get("delivered_on")
        try:
            endpoint = date.fromisoformat(delivered_on) if delivered_on else None
        except (TypeError, ValueError):
            endpoint = None
    else:
        endpoint = today

    if endpoint is not None and (endpoint - promised).days > LATE_COUPON_DAYS:
        return float(LATE_COUPON_VALUE)
    return 0.0


def max_discount_pct(tier: str) -> int:
    return MAX_DISCOUNT_PCT.get(tier, 5)


def offer_allowed(last_offer_on: str | None, today: date) -> bool:
    """[RES-102] TODO - True if the customer never had an offer, or the last one is at least OFFER_COOLDOWN_DAYS old."""
    if not last_offer_on:
        return True
    try:
        return (today - date.fromisoformat(last_offer_on)).days >= OFFER_COOLDOWN_DAYS
    except (TypeError, ValueError):
        return True


def clamp_discount(requested_pct: float, tier: str) -> int:
    """[RES-102] TODO - Hard guardrail: round the requested discount and clamp it to [0, max_discount_pct(tier)]."""
    try:
        requested = round(float(requested_pct))
    except (TypeError, ValueError, OverflowError):
        requested = 0
    return max(0, min(requested, max_discount_pct(tier)))


def refund_timeline(payment_method: str) -> str:
    """Exact refund timeline from the Returns and Refunds Policy - quoted verbatim to customers."""
    if payment_method == "Cash on delivery":
        return "within 24 hours to your Zyrovo Wallet (or 5-7 business days to a bank account)"
    return "within 5-7 business days to your original payment method"
