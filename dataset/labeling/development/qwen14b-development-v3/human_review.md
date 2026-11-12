# V3 development review

Reviewed in project discussion on November 11, 2026. These are post-comparison
review judgments, not independent human annotations or validation results.
Original human CSVs and model predictions remain unchanged.

## Human reference selection

- Use the assigned annotator for each of 80 unique development records.
- Use Minnie's labels for the 20 shared records; this is a selected reference,
  not proof of unanimous agreement.
- Apply the review corrections below separately from original annotations.
- The notebook does not automatically read this document.

## Agreed human corrections

| Record | Reviewed topic | Reviewed geography | Decision | Reason |
| --- | --- | --- | --- | --- |
| `t1_fa93kby` | irrelevant | US | exclude | Welfare and healthcare discussion; job references do not establish immigrant employment. |
| `t1_nsbfj4r` | irrelevant | US | exclude | Profiling and detention discussion without substantive immigrant-employment effects. |
| `t1_e1r4s8m` | relevant | US | keep | Meaningful comparison involving migrant workers and a day-labor example. |
| `t1_mc7ztua` | relevant | other | exclude | Work authorization in Japan; America is only a passing mention. |
| `t3_1degexl` | relevant | mixed | keep | H1B status, US reentry, and Canadian visitor-visa requirements. |

## Additional review judgments

These were proposed during review; they are not a new independent annotation round.

- `t1_ge6vros`: keep; relevant / mixed. This supersedes the earlier suggestion
  to exclude. It discusses post-study work visas and employment pathways involving
  the US and other countries.
- `t1_nmht3am`: keep; discusses detention preventing a legal immigrant from working.
- `t3_1j3ttp8`: provisionally keep; title concerns H1B entry documentation, but the
  body focuses on H4/NEXUS. This remains a scope-boundary example.
- `t1_h859n5k`: exclude, confirmed by the user. H1B data is a source for a general
  salary comparison rather than substantive immigrant-labor discussion.
- `t1_dvcl613`: unresolved scope interpretation. The user prefers keep because
  work visas are mentioned; the current guide's incidental-mention rule suggests
  exclude. Do not silently treat this as a settled correction or rule change.

## Remaining V3 model errors identified in review

- Should keep: `t3_1k0t4jp`, `t3_cbjrr0`, `t1_ewiyy1q`, `t1_nhajkfm`,
  `t3_zpl9qg`.
- Should exclude: `t1_h859n5k`, `t1_fa93kby`, `t1_nsbfj4r`.
- Additional disputed error: `t1_dvcl613`, depending on the scope decision above.

## Interpretation and next step

- V3 generated 100 predictions: 77 keep, 22 exclude, and 1 uncertain.
- Its geography labels were 80 US, 11 other, 8 unclear, and 1 mixed.
- The exported disagreement CSV had 12 rows against the original selected human
  reference. It omits errors where the model agrees with an outdated human label.
- The discussion identified eight clear final-decision errors plus the disputed
  `t1_dvcl613` case, subject to the provisional judgments above. These are manual
  development findings, not a held-out accuracy estimate or an exhaustive audit
  of all human-model agreements.
- Keep V3 for validation; do not change the prompt based on validation examples.
- Relevance labels do not include stance. Practical visa questions can qualify
  without political opinions.
