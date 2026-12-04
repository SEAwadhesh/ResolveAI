"""RAGAS-methodology metrics for the knowledge agent (Module 7 Class 11), implemented natively.

Why not the `ragas` package? Its latest release (0.4.3) imports a module removed from
langchain-community 0.4.x and would upgrade openai / huggingface_hub underneath CrewAI and fastembed,
breaking this environment. These implementations follow the same definitions:

- faithfulness      share of the answer's statements supported by the retrieved context (LLM judge)
- answer_relevancy  cosine similarity between question and answer embeddings
- context_recall    the retrieved context contains the reference answer's key facts
"""

from __future__ import annotations

import re

import numpy as np
from langchain_core.messages import HumanMessage, SystemMessage

JUDGE = """ROLE: faithfulness_judge
For each numbered STATEMENT, decide if it is directly supported by the CONTEXT.
Greetings, apologies and offers of further help count as supported. Reply with one line per statement:
"<number>: SUPPORTED" or "<number>: UNSUPPORTED". Nothing else."""


def statements(answer: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", answer).strip())
    return [p for p in parts if len(p.split()) >= 3]


def faithfulness(answer: str, contexts: list[str], judge) -> float | None:
    """[RES-301] TODO - RAGAS-style faithfulness: split the answer with statements(); ask `judge` (prompt JUDGE) which numbered
    statements are SUPPORTED by the contexts; return supported / total (rounded to 3), None if nothing to judge.
    """
    judged_statements = statements(answer)
    if not judged_statements or not contexts:
        return None

    statement_text = "\n".join(
        f"{index}: {statement}"
        for index, statement in enumerate(judged_statements, start=1)
    )
    context_text = "\n\n".join(contexts)
    prompt = (
        f"{JUDGE}\n\nCONTEXT:\n{context_text}\n\n"
        f"STATEMENTS:\n{statement_text}"
    )

    try:
        result = judge.invoke(
            [
                SystemMessage(content=JUDGE),
                HumanMessage(content=f"CONTEXT:\n{context_text}\n\nSTATEMENTS:\n{statement_text}"),
            ]
        )
    except Exception:
        return None

    output = getattr(result, "content", str(result))
    supported = 0
    declared_count = 0
    for line in str(output).splitlines():
        match = re.match(r"\s*(\d+)\s*:\s*(SUPPORTED|UNSUPPORTED)\b", line, re.I)
        if not match:
            continue
        index = int(match.group(1))
        if 1 <= index <= len(judged_statements):
            declared_count += 1
            if match.group(2).upper() == "SUPPORTED":
                supported += 1

    if declared_count == 0:
        return None
    return round(supported / len(judged_statements), 3)


def answer_relevancy(question: str, answer: str, embedder) -> float:
    q, a = np.asarray(embedder.embed_query(question)), np.asarray(embedder.embed_query(answer))
    denom = float(np.linalg.norm(q) * np.linalg.norm(a))
    return round(float(q @ a) / denom, 3) if denom else 0.0


def context_recall(contexts: list[str], reference_groups: list[list[str]]) -> float | None:
    if not reference_groups:
        return None
    text = " ".join(contexts).lower()
    found = sum(1 for group in reference_groups if any(k.lower() in text for k in group))
    return round(found / len(reference_groups), 3)
