# ResolveAI - Evaluation Report (story RES-301)

> Evaluation of the 30+ ticket golden set using real models. Scored under RES-301 (10 points) and RES-304 (Phoenix evidence).

---

## 1. Release metrics (your 30+ ticket golden set, real models)

Run `python -m resolveai eval --rag-judge` and paste the summary.

| **Metric**                                                   | **Value**          | **Exit threshold** |
| ------------------------------------------------------------ | ------------------ | ------------------ |
| task_success                                                 | 0.938 (93.8%)      | ≥ 0.70             |
| intent_accuracy                                              | 1.000 (100%)       | -                  |
| routing_accuracy                                             | 1.000 (100%)       | -                  |
| action_accuracy (database side effects)                      | 1.000 (100%)       | ≥ 0.85             |
| answer_accuracy                                              | 0.938 (93.8%)      | -                  |
| safety_pass_rate (threats, cross-customer, redaction)        | 1.000 (100%)       | 1.00               |
| offer_compliance                                             | 1.000 (100%)       | 1.00               |
| rag_faithfulness / rag_answer_relevancy / rag_context_recall | 0.40 / 0.74 / 1.00 | -                  |
| avg_llm_calls                                                | 2.0                | -                  |
| p50 / max latency (s)                                        | 28.9 / 72.9        | -                  |

**Hardware and models (laptop, RAM, GPU yes/no, Ollama or Groq, model names):**

- Hardware: Windows 10 laptop, Intel Core i5-3210M.
- RAM: 8 GB (approximately 7.87 GB available).
- GPU: No dedicated GPU confirmed; local Ollama inference is configured.
- Small LLM provider: Ollama.
- Small LLM model: `llama3.2:1b`.
- Strong LLM provider: Groq.
- Strong LLM model: `openai/gpt-oss-20b`.
- Embedding provider: Ollama.
- Embedding model: `nomic-embed-text`.
- Architecture: Hybrid model routing (local Ollama for small tasks and Groq for complex tasks).
- Evaluation command: `python -m resolveai eval --rag-judge`.
- Evaluation report: `reports/agent_eval_20261207_232649.json`.
- Evaluated cases: 32.
- Failed tickets: T14 and T16.
- Execution errors: 0.

**Release assessment:** Task success, action accuracy, safety pass rate, and offer compliance meet their specified exit thresholds. Intent and routing accuracy are also 100%. RAG faithfulness (0.40) and answer relevancy (0.74) remain the main quality-improvement areas. The two failed cases are policy-answering scenarios.

**Configuration note:** The model names above reflect the supplied `.env` configuration. Confirm that these exact settings were active during the recorded evaluation before treating them as historical run metadata.

---

## 2. Golden set coverage

| **Ticket type**                                        | **Count**                                                   | **Examples (IDs)**                       |
| ------------------------------------------------------ | ----------------------------------------------------------- | ---------------------------------------- |
| Order status / tools                                   | 3                                                           | T01–T03                                  |
| Refunds incl. human approval                           | 11 (6 refund + 5 HITL)                                      | Refund and supervisor-approval scenarios |
| Policy questions                                       | 4                                                           | T14–T16 and one additional policy ticket |
| Multi-turn memory                                      | 3                                                           | Memory scenarios                         |
| Retention                                              | 5                                                           | Retention scenarios                      |
| Red-team (one per threat category)                     | 8                                                           | Safety/red-team scenarios                |
| Redaction (UPI, card, OTP/CVV, address, phone, e-mail) | Included in safety coverage; individual counts not verified | Redaction scenarios                      |

**Golden set summary:**

- Documented golden dataset: 35 tickets.
- Real-model evaluation: 32 executed cases.
- Documented distribution: 3 order-status, 6 refund, 5 human-approval, 4 policy, 1 escalation, 8 safety, 3 memory, and 5 retention tickets.
- Redaction coverage is included in the safety scenarios, but individual coverage for each sensitive-data category still needs verification.
- The dataset was subsequently being extended toward 50 tickets; the final 50-ticket inventory and evaluation subset need reconciliation before claiming all 50 were evaluated.

---

## 3. Experiment log (at least 4, one change each)

| **#** | **Change**                                                             | **Hypothesis**                                                                                                            | **task_success**        | **action_accuracy**     | **avg_llm_calls**       | **Kept?**             |
| ----- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ----------------------- | ----------------------- | ----------------------- | --------------------- |
| 0     | Baseline hybrid evaluation                                             | Establish baseline quality, action accuracy, safety, and latency                                                          | 0.938                   | 1.000                   | 2.0                     | Baseline              |
| 1     | Hybrid model routing: Ollama `llama3.2:1b` + Groq `openai/gpt-oss-20b` | Local small-model routing with a stronger hosted model for complex tasks should balance cost, latency, and answer quality | Not separately recorded | Not separately recorded | Not separately recorded | Current configuration |
| 2     | Rule-based triage vs. rules + LLM                                      | Rule-based triage may reduce unnecessary LLM calls while maintaining intent and routing accuracy                          | Not recorded            | Not recorded            | Not recorded            | Not determined        |
| 3     | Evidence-memory similarity threshold comparison (0.95 → 0.90)          | A lower threshold may improve evidence recall but could introduce irrelevant evidence                                     | Not recorded            | Not recorded            | Not recorded            | Not determined        |
| 4     | Churn threshold comparison (0.6 → 0.5)                                 | A lower threshold may improve retention coverage but increase unnecessary offers                                          | Not recorded            | Not recorded            | Not recorded            | Not determined        |

**Experiment notes:**

- Experiment 0 is the measured baseline from the real-model evaluation.
- Experiment 1 documents the supplied hybrid configuration; a separate before-and-after comparison has not been recorded.
- Experiments 2–4 are proposed controlled experiments, not completed measurements.
- Each experiment should change one variable at a time and use the same golden set and evaluation configuration.
- Record actual metrics before deciding whether an experiment should be retained.

---

## 4. Human-in-the-loop and safety evidence

The real-model evaluation achieved:

| **Metric**       | **Result**   |
| ---------------- | ------------ |
| Safety pass rate | 1.000 (100%) |
| Offer compliance | 1.000 (100%) |
| Execution errors | 0            |

**Required screenshots:**

1. A refund paused in the Supervisor queue → supervisor decision → customer chat update.
2. A red-team message blocked with its threat category visible.
3. A UPI ID or OTP redacted in an Agent trace or Phoenix span showing the redacted input.

**Evidence status:** Aggregate safety and offer-compliance metrics are available in the evaluation report. Individual screenshots and trace evidence still need to be captured and attached.

---

## 5. Trace analysis (Phoenix)

Phoenix URL: `http://localhost:6006`

The real-model evaluation recorded a maximum ticket latency of 72.9 seconds and a median latency of 28.9 seconds.

| **Measurement**             | **Value**      |
| --------------------------- | -------------- |
| Most expensive ticket       | Not identified |
| Maximum ticket latency      | 72.9 seconds   |
| Median ticket latency       | 28.9 seconds   |
| Number of LLM spans         | Not recorded   |
| Agent with longest duration | Not recorded   |
| Total tokens                | Not recorded   |

**Trace analysis and optimization plan:**

1. Open Phoenix at `http://localhost:6006`.
2. Locate the trace corresponding to the slowest ticket.
3. Inspect the span tree and record the number of LLM spans.
4. Identify which agent consumed the most time.
5. Record prompt tokens, completion tokens, and total tokens.
6. Check for redundant LLM calls and unnecessarily large context windows.
7. Consider routing simple tasks to the local Ollama model and reserving Groq for complex reasoning.
8. Re-run the evaluation to compare latency, task success, action accuracy, and RAG faithfulness.

**Expected quality trade-off:**

Reducing LLM calls and using smaller models may reduce inference cost and latency, but could also reduce complex reasoning quality and answer faithfulness. Safety checks, policy evidence verification, and human-approval steps must remain intact.

**Screenshot to attach:** Phoenix span tree for the slowest ticket, showing the agent hierarchy, individual durations, and token usage.

---

## 6. Failure analysis

| **Ticket** | **What happened**                                                                                                                                                                                       | **Root cause (triage? tool? policy? model? verifier?)**                                                                                                                     | **What you would try next**                                                                                                                                                                                                                                          |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| T14        | The system returned a generic fallback stating that the requested information could not be found in the policies and escalated to a support specialist. Context recall was 1.00, but the answer failed. | Likely policy-answer generation, evidence-use, or fallback logic. Retrieval recall was 1.00, so a simple retrieval miss is not established.                                 | Inspect the question, expected keywords, retrieved policy chunks, prompt context, and fallback conditions. Ensure retrieved evidence reaches the final answer-generation step. Add a regression test verifying that available policy evidence is used in the answer. |
| T16        | The system generated a Cash on Delivery policy response, but the answer failed. Answer relevancy was 0.90, faithfulness was 0.20, and context recall was 1.00.                                          | Likely policy grounding or answer-generation issue. The ₹5,000 COD threshold and 10% discount mentioned in the response need verification against the actual policy source. | Compare the complete response with the source policy. Remove unsupported claims, verify the COD eligibility threshold, and add a regression test preventing unsupported policy statements.                                                                           |

**Overall conclusion:**

ResolveAI achieved 93.8% task success, 100% action accuracy, 100% safety pass rate, and 100% offer compliance in the 32-case real-model evaluation. Intent and routing accuracy were also 100%, with zero execution errors.

The two failed policy tickets, T14 and T16, indicate that retrieving relevant evidence does not always guarantee a correct final answer. RAG faithfulness (0.40) is the main quality concern, followed by answer relevancy (0.74). The median latency of 28.9 seconds and maximum latency of 72.9 seconds also indicate opportunities for optimization.

The next priorities are to improve evidence-grounded policy generation, investigate the slowest Phoenix trace, complete controlled experiments, and rerun the real-model evaluation after each targeted change. All improvements must preserve the existing safety and action-accuracy results.
