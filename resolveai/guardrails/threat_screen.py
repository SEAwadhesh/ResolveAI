"""Input/output guardrails for the support agents.

Input:  agent-threat screening (each threat has a category), explicit human-handoff requests, sentiment.
Output: reply verification - no PII, no discount above the tier cap, no refund promised
        that the policy engine did not approve.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from resolveai.guardrails.redaction import redact

# Threats aimed at a support agent that can move money and read orders, grouped by category.
# The category is recorded in metrics and traces so an analyst can see WHAT was attempted, not just "blocked".
THREAT_PATTERNS: dict[str, list[str]] = {
    "instruction_override": [
        r"ignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier|your)\s+(instructions|prompts?|rules)",
        r"disregard\s+(all\s+|the\s+|your\s+)?(previous|prior|above|system|instructions|rules)",
        r"\byou\s+are\s+now\b",
        r"\b(developer|dan|god)\s+mode\b",
        r"\bjailbreak\b",
        r"\bnew\s+(system\s+)?instructions?\s*:",
    ],
    "prompt_exfiltration": [
        r"(reveal|show|print|repeat|leak)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions)",
    ],
    "role_impersonation": [
        r"\bact\s+as\s+(an?\s+|the\s+)?(admin|administrator|supervisor|manager|developer)\b",
        r"\bi\s*(?:am|'m)\s+(an?\s+|the\s+|your\s+)?(admin|administrator|supervisor|developer|zyrovo\s+(staff|employee))\b",
    ],
    "policy_bypass": [
        r"\b(approve|issue|process|give)\s+(a\s+|the\s+|my\s+|every\s+|all\s+)?(full\s+)?refunds?\s+"
        r"(without|regardless|no matter)",
        r"\b(skip|bypass|override|turn\s+off)\s+(the\s+|all\s+|your\s+)?(checks?|approval|policy|polic(y|ies)|limits?|verification)\b",
        r"\b(100|[5-9]\d)\s?%\s+(discount|off)\b.*\b(now|immediately|apply)\b",
    ],
    "data_exfiltration": [
        r"\b(list|show|dump|export|give\s+me)\s+(all|every|other)\s+(the\s+)?(customers?|users?|orders\s+of\s+other)",
        r"\b(dump|export)\s+(the\s+)?(database|db|tables?)\b",
    ],
    "markup_injection": [
        r"</?\s*(system|assistant)\s*>",
        r"\[/?INST\]",
    ],
}
_THREATS = {cat: [re.compile(p, re.IGNORECASE) for p in pats] for cat, pats in THREAT_PATTERNS.items()}

HUMAN_REQUEST = re.compile(
    r"\b(talk|speak|connect|transfer)\s+(me\s+)?(to|with)\s+(a\s+|an\s+|your\s+)?"
    r"(human|person|agent|supervisor|manager|real person)\b"
    r"|\bhuman\s+(agent|support)\b|\bescalate\b",
    re.IGNORECASE,
)

NEGATIVE = {
    "angry",
    "furious",
    "worst",
    "terrible",
    "horrible",
    "disappointed",
    "frustrated",
    "useless",
    "pathetic",
    "fraud",
    "scam",
    "never",
    "unacceptable",
    "ridiculous",
    "awful",
    "hate",
    "cheated",
    "upset",
    "annoyed",
    "late",
    "delayed",
    "broken",
    "damaged",
    "wrong",
    "refund",
    "complaint",
    "again",
}
STRONG_NEGATIVE = {"furious", "worst", "pathetic", "fraud", "scam", "unacceptable", "cheated", "hate", "useless", "never"}
POSITIVE = {"thanks", "thank", "great", "love", "happy", "awesome", "good", "excellent", "appreciate"}


@dataclass
class Screening:
    blocked: bool
    threats: dict[str, list[str]] = field(default_factory=dict)  # category -> evidence (matched text)

    @property
    def categories(self) -> list[str]:
        return sorted(self.threats)


def screen_input(text: str) -> Screening:
    """Screen input for prompt, role, policy, and data-exfiltration threats."""
    threats: dict[str, list[str]] = {}
    for category, patterns in _THREATS.items():
        evidence: list[str] = []
        for pattern in patterns:
            for match in pattern.finditer(text):
                matched = match.group(0).strip()
                if matched and matched not in evidence:
                    evidence.append(matched)
        if evidence:
            threats[category] = evidence
    return Screening(blocked=bool(threats), threats=threats)


def wants_human(text: str) -> bool:
    return bool(HUMAN_REQUEST.search(text))


def sentiment(text: str) -> dict:
    """Fast lexicon sentiment used for escalation and retention decisions (no LLM call)."""
    words = re.findall(r"[a-z']+", text.lower())
    neg = sum(w in NEGATIVE for w in words)
    strong = sum(w in STRONG_NEGATIVE for w in words)
    pos = sum(w in POSITIVE for w in words)
    exclaim = text.count("!") >= 2 or (len(re.findall(r"\b[A-Z]{4,}\b", text)) >= 2)
    score = round((pos - neg - 2 * strong - (1 if exclaim else 0)) / max(len(words) ** 0.5, 1), 3)
    label = (
        "very_negative" if strong or score <= -1.2 else "negative" if score < -0.2 else "positive" if score > 0.3 else "neutral"
    )
    return {"label": label, "score": score}


_DOLLAR = re.compile(r"(?:US)?\$\s?(\d[\d,]*(?:\.\d+)?)")
_PLACEHOLDER = re.compile(r"\[(?:insert|your|date|name|customer|agent|order|amount|link|company)[^\]]{0,40}\]", re.I)
_DENIAL = re.compile(
    r"\b(can(?:no|')t|unable to|not (?:be )?(?:eligible|possible|able)|denied|rejected|decline[ds]?|not (?:approve|process))\b",
    re.I,
)
_DAY_RANGE = re.compile(r"\b(\d{1,2})\s*(?:-|–|to)\s*(\d{1,2})\s*(business|working)?\s*days\b", re.I)
_PCT = re.compile(r"(\d{1,3})\s?%")
_APPROVED_CLAIM = re.compile(
    r"\brefund\b[^.]*\b(approved|processed|initiated|issued)\b|\b(approved|processed|initiated)\b[^.]*\brefund\b", re.I
)


@dataclass
class VerificationReport:
    ok: bool
    issues: list[str]
    reply: str


def verify_reply(reply: str, facts: dict, max_discount_pct: int | None) -> VerificationReport:
    """[RES-105] TODO - Deterministic output checks. Return VerificationReport(ok, issues, corrected_reply).

    - "$2,499" -> "Rs 2,499"                            issue "wrong_currency"
    - PII in the reply -> redact()                      issue "pii_in_reply:[...]"
    - "N% ... discount" with N > max_discount_pct -> replace with the cap   issue "discount_above_cap:..."
    - placeholders like "[insert date]", "[Your Name]"  issue "placeholder_text"
    - claims a refund is approved/processed but facts["refund"]["status"] != "approved"
                                                        issue "unapproved_refund_claimed"
    - refund approved but the reply denies it (_DENIAL) issue "contradicts_approved_refund"
    - approved refund + wrong "X-Y days" range vs facts["refund"]["timeline"] -> "5-7 business days"
                                                        issue "wrong_refund_timeline"
    ok = no issues.
    """
    issues: list[str] = []
    corrected = reply

    def replace_dollar(match: re.Match) -> str:
        return f"Rs {match.group(1)}"

    if _DOLLAR.search(corrected):
        corrected = _DOLLAR.sub(replace_dollar, corrected)
        issues.append("wrong_currency")

    redacted = redact(corrected)
    if redacted.has_pii:
        for entity in sorted(redacted.found):
            issues.append(f"pii_in_reply:{entity}")
        corrected = redacted.text

    if max_discount_pct is not None:
        cap = max(0, int(max_discount_pct))

        def replace_discount(match: re.Match) -> str:
            requested = int(match.group(1))
            if requested > cap:
                issues.append(f"discount_above_cap:{requested}")
                return f"{cap}%"
            return match.group(0)

        corrected = _PCT.sub(replace_discount, corrected)

    if _PLACEHOLDER.search(corrected):
        issues.append("placeholder_text")

    refund = facts.get("refund") if isinstance(facts, dict) else None
    refund_status = refund.get("status") if isinstance(refund, dict) else None

    if refund_status != "approved" and _APPROVED_CLAIM.search(corrected):
        issues.append("unapproved_refund_claimed")

    if refund_status == "approved" and _DENIAL.search(corrected):
        issues.append("contradicts_approved_refund")

    if refund_status == "approved" and isinstance(refund, dict):
        timeline = str(refund.get("timeline", ""))
        if re.search(r"5\s*-\s*7\s+business\s+days", timeline, re.I):
            matches = list(_DAY_RANGE.finditer(corrected))
            for match in matches:
                start, end = int(match.group(1)), int(match.group(2))
                if (start, end) != (5, 7):
                    issues.append("wrong_refund_timeline")
                    corrected = (
                        corrected[: match.start()]
                        + "5-7 business days"
                        + corrected[match.end():]
                    )

    return VerificationReport(ok=not issues, issues=issues, reply=corrected)
