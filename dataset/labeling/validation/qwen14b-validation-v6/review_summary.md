# V6 final-decision review

Updated November 14, 2026. Original Qwen predictions are unchanged.

- Scope: 400 records (200 posts, 200 comments).
- V6 output: 143 keep, 257 exclude, zero uncertain; all 400 processed successfully.
- Initial assistant review: 29 final-decision errors, 20 borderline cases, 351 agreements.
- Subsequent group decisions on seven borderline cases add three errors.
- Current working count: **32/400 = 8%**. This combines 29 assistant-identified
  errors with three additional group-resolved errors; it is not a complete
  independent human adjudication or a finalized held-out accuracy estimate.
- Thirteen borderline cases remain unresolved. One case is acceptable either way.
- The team's target is less than 10% error; unresolved cases could change the count.
- This sample informed V6 prompt changes and is no longer untouched validation.

## Group decisions

| Record | Group decision | V6 decision | Result |
| --- | --- | --- | --- |
| t3_z723gw | exclude | exclude | agree |
| t3_s8nxse | keep | exclude | error |
| t3_dgox8a | exclude | exclude | agree |
| t3_1ns6t79 | keep | exclude | error |
| t3_1n4ehhu | exclude | keep | error |
| t3_3ggy9j | exclude | exclude | agree |
| t3_1cm9ftu | either acceptable | exclude | acceptable ambiguity |

Practical questions with mild frustration generally remain non-political unless
there is substantive institutional evaluation, group treatment, or broader effects.
A question can still be political; question form alone does not justify exclusion.

## Files

- `final_decision_review.csv`: all 400 original review judgments, full text,
  Qwen reasons, and added group decisions/status. Assistant judgments are preserved.
- `final_decision_errors.csv`: the original 29 assistant-identified errors, not
  the expanded working count of 32.
- `predictions.jsonl`: original V6 predictions.

## Final filter

- Keep only topic relevant AND geography US/mixed AND political content political.
- Exclude if topic irrelevant OR geography other OR content non-political.
- Remaining unresolved topic/geography combinations are uncertain.
- `relevance_decision` preserves the topic/geography-only result.
