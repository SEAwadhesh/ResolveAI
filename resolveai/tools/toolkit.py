"""Agent tools. Plain, typed Python functions; also exposed as LangChain tools and over MCP.

Security: tools are bound to ONE authenticated customer. An agent cannot read or act on
another customer's orders even if a user (or a prompt injection) asks it to - OWASP API1
(broken object-level authorisation) is enforced in code, not in the prompt.
"""

from __future__ import annotations

from datetime import date

from langchain_core.tools import StructuredTool

from resolveai.ml.models import churn_probability, loyalty_tier
from resolveai.store.db import DuplicateRefundError, Store
from resolveai.tools import policy_engine as pe

NOT_FOUND = {"error": "order_not_found", "message": "No order with that ID was found on this customer's account."}


class Toolkit:
    def __init__(self, store: Store, settings, retriever=None):
        self.store = store
        self.s = settings
        self.retriever = retriever

    @property
    def today(self) -> date:
        return self.s.today

    # ------------------------------------------------------------------ ownership guard
    def _owned_order(self, customer_id: str, order_id: str) -> dict | None:
        order = self.store.get_order(order_id.strip())
        return order if order and order["customer_id"] == customer_id else None

    # ------------------------------------------------------------------ tools
    def lookup_order(self, customer_id: str, order_id: str) -> dict:
        """[RES-103] TODO - Return order details for ONE of this customer's orders (use self._owned_order; NOT_FOUND otherwise).

        Include: order_id, product, category, amount, status, payment_method, ordered_on, promised_on, delivered_on,
        carrier, tracking_id, days_past_promised_date (only for pending orders, never negative),
        late_delivery_coupon (policy engine) and the last 4 tracking events.
        """
        raise NotImplementedError("RES-103: implement lookup_order")

    def list_customer_orders(self, customer_id: str) -> list[dict]:
        return [
            {k: o[k] for k in ("order_id", "product", "amount", "status", "ordered_on")}
            for o in self.store.list_orders(customer_id, limit=8)
        ]

    def customer_profile(self, customer_id: str) -> dict:
        c = self.store.get_customer(customer_id)
        if not c:
            return {"error": "customer_not_found"}
        tier = loyalty_tier(c, self.s.models_dir)
        return {
            "customer_id": c["customer_id"],
            "first_name": c["name"].split()[0],
            "city": c["city"],
            "tier": tier,
            "churn_probability": churn_probability(c, self.s.models_dir),
            "max_discount_pct": pe.max_discount_pct(tier),
            "offer_allowed": pe.offer_allowed(c["last_offer_on"], self.today),
            "complaints_90d": c["complaints_90d"],
            "late_deliveries": c["late_deliveries"],
        }  # deliberately no email / phone: agents do not need PII

    def check_refund_eligibility(self, customer_id: str, order_id: str, reason: str) -> dict:
        """[RES-103] TODO - Ownership check, then policy_engine.evaluate_refund (pass the number of existing refunds).
        Return {"order_id", "product", **decision.to_dict()} or NOT_FOUND.
        """
        raise NotImplementedError("RES-103: implement check_refund_eligibility")

    def create_refund(self, customer_id: str, order_id: str, reason: str, thread_id: str | None = None) -> dict:
        """[RES-103] TODO - Create a refund only if the policy engine says it is eligible - never trust the caller.

        - Not owned -> {"created": False, **NOT_FOUND}.
        - IDEMPOTENCY: if a refund for this order already exists with the same thread_id, return it with
          {"created": False, "reused": True, ..., "needs_approval": status == "pending_approval",
          "code"/"explanation" from the policy engine} - the explanation must survive the resume.
          (LangGraph re-runs an interrupted node when it resumes - without this you create duplicates.)
        - Not eligible -> {"created": False, **check}.
        - Eligible -> status "pending_approval"/decided_by "pending" if needs_approval, else "approved"/"auto";
          store.create_refund(..., thread_id) and return {"created": True, **refund, "needs_approval", "code", "explanation"}.
        """
        raise NotImplementedError("RES-103: implement create_refund")

    def search_policies(self, query: str) -> list[dict]:
        if self.retriever is None:
            return []
        try:
            hits = self.retriever.search(query)
        except Exception:  # embedding backend down: degrade to "no policy found", never crash the conversation
            return []
        return [{"policy": h.policy, "section": h.section, "text": h.text, "score": h.score} for h in hits]

    # ------------------------------------------------------------------ LangChain adapters
    def langchain_tools(self, customer_id: str) -> list[StructuredTool]:
        """[RES-103] TODO - Return StructuredTools for the ReAct order agent:
        lookup_order(order_id), list_my_orders(), search_policies(query).

        SECURITY: bind customer_id in a closure - it must NOT be a tool argument the LLM can choose.
        Write clear docstrings: the LLM picks tools by reading them.
        """
        raise NotImplementedError("RES-103: implement langchain_tools")
