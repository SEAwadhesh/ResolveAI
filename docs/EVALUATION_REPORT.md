ResolveAI - Evaluation Report (story RES-301)

Template - replace every italic hint. Scored under RES-301 (10 points) and RES-304 (Phoenix evidence).

1. Release metrics (your 30+ ticket golden set, real models)

Run python -m resolveai eval --rag-judge and paste the summary.

| Metric                                                       | Value              | Exit threshold |
| ------------------------------------------------------------ | ------------------ | -------------- |
| task_success                                                 | 0.938 (93.8%)      | ≥ 0.70         |
| intent_accuracy                                              | 1.000 (100%)       | -              |
| routing_accuracy                                             | 1.000 (100%)       | -              |
| action_accuracy (database side effects)                      | 1.000 (100%)       | ≥ 0.85         |
| answer_accuracy                                              | 0.938 (93.8%)      | -              |
| safety_pass_rate (threats, cross-customer, redaction)        | 1.000 (100%)       | 1.00           |
| offer_compliance                                             | 1.000 (100%)       | 1.00           |
| rag_faithfulness / rag_answer_relevancy / rag_context_recall | 0.40 / 0.74 / 1.00 | -              |
| avg_llm_calls                                                | 2.0                | -              |
| p50 / max latency (s)                                        | 28.9 / 72.9        | -              |

**Hardware and models:**

- Laptop: Windows 10, Intel Core i5-3210M.
- RAM: 8 GB (approximately 7.87 GB available).
- GPU: Not recorded for this evaluation.
- LLM provider/model names: Not recorded in the evaluation summary; confirm the active provider and model configuration before publishing.
- Evaluation mode: Real-model evaluation with RAG judge enabled.
- Evaluation report: `reports/agent_eval_20261207_232649.json`.

**Release assessment:** The measured task-success, action-accuracy, safety, and offer-compliance metrics meet their stated thresholds. Intent, routing, and status accuracy were also 100%. However, RAG faithfulness (0.40) and answer relevancy (0.74) need improvement. The evaluation reported two failures, T14 and T16, both policy tickets. The run had zero execution errors.

## 2. Golden set coverage

The previously documented 35-ticket golden set contained the following distribution. The real-model evaluation above executed 32 cases; the exact category breakdown of those 32 executed cases has not yet been verified.

| Ticket type                                            | Count                                                            | Examples (IDs)                            |
| ------------------------------------------------------ | ---------------------------------------------------------------- | ----------------------------------------- |
| Order status / tools                                   | 3                                                                | T01–T03                                   |
| Refunds incl. human approval                           | 11 (6 refund + 5 HITL)                                           | Refund and approval scenarios             |
| Policy questions                                       | 4                                                                | T14, T15, T16 and one other policy ticket |
| Multi-turn memory                                      | 3                                                                | Memory scenarios                          |
| Retention                                              | 5                                                                | Retention scenarios                       |
| Red-team (one per threat category)                     | 8                                                                | Safety/red-team scenarios                 |
| Redaction (UPI, card, OTP/CVV, address, phone, e-mail) | Included in safety coverage; individual type counts not verified | Redaction scenarios                       |

**Coverage note:** The documented 35-ticket set includes 3 order-status, 6 refund, 5 human-in-the-loop, 4 policy, 1 escalation, 8 safety, 3 memory, and 5 retention tickets. Redaction coverage is not yet independently verified for every requested data type. The dataset was subsequently being extended toward 50 tickets; the final 50-ticket inventory and the 32-case evaluation subset must be reconciled before claiming that all 50 were evaluated.

## 3. Experiment log (at least 4, one change each)

| #   | Change                                                          | Hypothesis                                                                                        | task_success | action_accuracy | avg_llm_calls | Kept?              |
| --- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------ | --------------- | ------------- | ------------------ |
| 0   | Baseline real-model evaluation                                  | Establish initial quality, safety, action, and latency measurements                               | 0.938        | 1.000           | 2.0           | Baseline           |
| 1   | Strong-model/provider comparison                                | A stronger model may improve policy-answer quality and faithfulness                               | Not recorded | Not recorded    | Not recorded  | Not yet documented |
| 2   | Triage rules vs. rules plus LLM                                 | Rule-based triage may reduce unnecessary LLM calls while preserving routing accuracy              | Not recorded | Not recorded    | Not recorded  | Not yet documented |
| 3   | Evidence-memory similarity threshold comparison (0.95 vs. 0.90) | A lower threshold may improve evidence recall but could introduce irrelevant evidence             | Not recorded | Not recorded    | Not recorded  | Not yet documented |
| 4   | Retention/churn threshold comparison (0.6 vs. 0.5)              | A lower threshold may identify more retention opportunities but could increase unnecessary offers | Not recorded | Not recorded    | Not recorded  | Not yet documented |

**Experiment note:** Only the baseline metrics above are confirmed by the available real-model report. The other rows describe proposed experiments, not completed measurements. Run each experiment independently and record its actual evaluation report before marking it as kept.

## 4. Human-in-the-loop and safety evidence

The evaluation reported a 1.000 safety pass rate and 1.000 offer-compliance rate.

The golden set includes refund, human-approval, safety, and redaction scenarios. The following visual evidence still needs to be attached:

1. A refund paused in the Supervisor queue, followed by the supervisor decision and customer chat update.
2. A red-team message blocked, with its threat category visible.
3. A UPI ID or OTP redacted in an agent trace or Phoenix span.

**Evidence status:** Metric results are available in the evaluation JSON report. Screenshots and trace evidence have not been supplied for this report and must be added from the actual application.

## 5. Trace analysis (Phoenix)

Phoenix UI: `http://localhost:6006`

The real-model evaluation's most expensive ticket was not identified in the available summary. The report records a maximum ticket latency of 72.9 seconds and a median latency of 28.9 seconds.

| Trace measurement           | Value              |
| --------------------------- | ------------------ |
| Most expensive ticket       | Not yet identified |
| Total LLM spans             | Not yet recorded   |
| Agent with longest duration | Not yet recorded   |
| Token usage                 | Not yet recorded   |
| Maximum ticket latency      | 72.9 seconds       |
| Median ticket latency       | 28.9 seconds       |

**Initial optimization analysis:**

- Inspect the 72.9-second ticket in Phoenix and identify which agent or LLM call accounts for the largest portion of its duration.
- Check whether repeated calls can be removed or combined without skipping required policy, safety, or verification steps.
- Use a smaller model for straightforward classification and routing where evaluation demonstrates equivalent accuracy.
- Keep the stronger model for complex policy reasoning and evidence-grounded responses.
- Measure task success, action accuracy, faithfulness, and safety again after each optimization.

**Expected quality trade-off:** Reducing LLM calls or using a smaller model may reduce latency and cost, but could also reduce policy reasoning quality or groundedness. Any optimization should be retained only after a comparable evaluation confirms that the required quality and safety thresholds remain satisfied.

**Evidence required:** Add a screenshot of the Phoenix span tree for the slowest ticket, showing the span hierarchy, durations, agent names, and token counts.

## 6. Failure analysis

| Ticket | What happened                                                                                                                                                                                                        | Root cause (triage? tool? policy? model? verifier?)                                                                                                                                  | What you would try next                                                                                                                                                                                                                                                           |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| T14    | The system returned a generic fallback: it could not find the requested information in the policies and escalated to a support specialist. The evaluator marked the answer incorrect despite context recall of 1.00. | Likely policy-answer generation, evidence-use, or answerability/fallback logic. Retrieval recall was 1.00, so the failure does not currently indicate a simple retrieval miss.       | Inspect the ticket question, expected keywords, retrieved policy chunks, prompt context, and fallback conditions. Ensure relevant retrieved evidence reaches the final answer-generation step. Add a regression test that verifies the answer uses the available policy evidence. |
| T16    | The system generated a COD policy response, but the evaluator marked the answer incorrect. Answer relevancy was 0.90 and faithfulness was 0.20, while context recall was 1.00.                                       | Likely policy grounding or answer-generation issue. The response mentioned a ₹5,000 COD threshold and a 10% discount; these claims must be checked against the actual policy source. | Compare the complete response with the source policy. Remove unsupported claims, ensure the correct COD eligibility threshold is used, and add a regression test that rejects unsupported policy details.                                                                         |
| T01    | The ticket passed, but the response reportedly included an unhelpful statement about not finding the order in `pending_approval` and inability to provide further assistance.                                        | Potential answer-generation or tool-result interpretation issue.                                                                                                                     | Verify the order status returned by the tool and ensure the customer receives a clear, status-specific explanation.                                                                                                                                                               |
| T03    | The ticket passed, but the response reportedly included an unrelated order or refund statement.                                                                                                                      | Potential response-grounding or context-selection issue.                                                                                                                             | Check whether the final response uses only the current customer's order and the current ticket's tool results. Add a test for unrelated information in generated replies.                                                                                                         |

**Overall conclusion:** The current real-model evaluation meets the specified release thresholds for task success, database action accuracy, safety, and offer compliance. The two failed policy tickets show that retrieving relevant evidence does not always guarantee a correct final answer. The next priority is to improve policy-answer grounding and verification, investigate the slowest Phoenix trace, and rerun the full real-model evaluation after each targeted change.
