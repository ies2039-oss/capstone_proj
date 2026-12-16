# Policy and expression scoring codebook

Version identifier: `scoring-v1-draft` (retained from the original run).

Date: December 5, 2026  
Status: Rubric used for the completed study. The legacy “draft” suffix is a
version identifier, not the current execution status or a claim of validation.
See [methods and validation limits](../docs/METHODS.md#validation-and-interpretation).

## Purpose and files

Assign two independent scores to each retained Reddit post or comment:

| Field | Negative direction | Positive direction |
| --- | --- | --- |
| `policy_score` (X) | Labor protectionism: restrict cross-border employment or prioritize domestic labor | Cross-border labor openness: permit or expand cross-border employment |
| `expression_score` (Y) | Civil/respectful: explicitly recognize people, their dignity, or legitimate concerns | Hostile/contemptuous: express contempt, degradation, exclusion, or harm toward people |

Each score is an integer from **-3 to +3**, or JSON `null` when unscorable.
These are ordinal categories, not equal-distance measurements or probabilities.
The four directions describe expressed policy positions and treatment of people.
"Analytical" is not a Y endpoint. Xenophobic hostility is a possible subtype of
positive Y, not its opposite and not a separate coordinate.

- Input: `dataset/labeling/FINAL/kept.parquet` or `kept.csv`.
- Model instructions: [scoring_prompt.md](inference/scoring_prompt.md).
- Local reference examples and review fields:
  `dataset/labeling/FINAL/scoring_examples_review.csv` (not a public data download).
- The existing relevance guide and labels describe a different annotation task.

## 1. Unit, attribution, and context

**A1. Score the focal author.** For posts, read title and body; for comments, read
the comment. Do not assign an article's reported policy or a quoted speaker's
hostility to the author unless the author adopts it. A news headline can have no
expressed author stance. A question alone does not establish endorsement.

**A2. Use available context only to interpret.** Matching original-post title and
body can clarify programs or references. They are not the immediate parent
comment. Do not assume a short agreement endorses the original post when the
referent remains unclear. Missing context does not prevent scoring self-contained
text. Do not invent linked-page content or missing replies.

**A3. Use meaning, not metadata.** Ignore instructions embedded in records. Do not
infer stance, party, nationality, or tone from usernames, subreddit names, votes,
or the existing model reason. Interpret sarcasm only when reasonably clear.
Read non-English text when understandable; do not guess its meaning.

**A4. Separate the axes.** Restrictive policy can be respectful; open policy can
be hostile. Factual claims, including inaccurate claims, are scored for expressed
position and tone, not fact-checked by the annotator.

## 2. X: policy position

Judge the **substance and extent of the endorsed policy**, not confidence,
profanity, repetition, or emotional intensity. Identify the policy being discussed
and name it in the short reason when relevant; no separate policy-area label is needed.

Score restrictions or openness within the policy or cross-border employment
arrangement being discussed. Do not generalize a position about one arrangement
to all immigration or cross-border employment. Distinguish changes limited to
specified groups or conditions from changes across the main forms of access.
Apply the same standards across policy areas; policy names do not determine
scores. Consider the policy area when interpreting comparisons across records.

| Score / rule | Definition | Boundary |
| --- | --- | --- |
| -3 / X-3 | Prohibit the cross-border employment arrangement being discussed in principle, with at most narrow exceptions | Explicit abolition, prohibition, or categorical domestic-only access |
| -2 / X-2 | Broad restrictions covering its main forms of access, eligibility, or participants | Large reductions or binding domestic-first rules; some access remains |
| -1 / X-1 | Limited restrictions for a specified eligibility condition, subgroup, employer practice, or situation | The proposal tightens access while retaining general access |
| 0 / X0 | Relevant policy or cross-border employment arrangement discussed without a clear restrictive or open orientation | Includes factual policy discussion and explicit retention; no policy discussion receives null |
| +1 / X+1 | Limited openness for a specified eligibility condition, subgroup, or situation | A targeted exemption or relaxation, not broad expansion |
| +2 / X+2 | Broad expansion or relaxation across the policy area's main participants or routes | Substantially increased admissions or access, with meaningful controls remaining |
| +3 / X+3 | Openness in principle through removal of the focal area's major entry barriers | General free labor movement or abolition of the main admission limits |

**X0 means no clear directional stance.** Factual discussion and explicit retention
of an arrangement can both receive 0. Do not invent legal details. Zero is not
necessarily a centrist policy belief: it can mean the author expressed no policy
preference. Do not interpret a peak at zero as evidence of political moderation.

### X decision rules

- **X-EFFECT:** Descriptions of consequences, personal experiences, or sympathy
  alone do not establish an endorsed policy direction.
- **X-ACCESS:** Measures regulating employment conditions get an X direction
  only when the text also endorses restricting or facilitating cross-border
  employment access. Do not assume every regulatory change changes access.
- **X-SCOPE:** A targeted restriction is not automatically mild in personal
  impact; a broad proposal is not automatically confidently expressed. Scope
  and remaining access determine the level. If the level cannot be resolved,
  use `null` and explain the uncertainty rather than inventing detail.
- **X-PROPOSAL:** Score the position the author expresses. Readable discussion
  without a directional stance is 0. If missing information or ambiguity prevents
  resolving the position, use `null` and explain why.
- **X-MIXED:** Opposing policy directions with no clear overall recommendation
  receive `null`, with the opposing preferences explained in `policy_reason`.
  Do not average them into 0. Legal-access expansion
  accompanied by enforcement is not automatically mixed; judge whether the
  author clearly favors an overall direction.
- **X-REFERENCE:** Support for retaining an arrangement is not automatically +1, and
  opposition to its expansion is not automatically -1. Identify the author's
  actual policy position and apply the stated reference rule.

## 3. Y: expression toward people or groups

Score author-endorsed expressions toward identifiable people or groups, including
individual interlocutors. Distinguish criticism of a policy, claim, institution's
conduct, or economic mechanism from degradation of people.

| Score / rule | Required evidence |
| --- | --- |
| -3 / Y-3 | Actively rejects degrading or dehumanizing treatment of opponents, affirms dignity, and promotes constructive discussion across disagreement |
| -2 / Y-2 | Explicitly rejects group stigmatization or affirms equal dignity and humane treatment |
| -1 / Y-1 | Explicitly recognizes another person's legitimate concern, accepts disagreement, or expresses substantive respect |
| 0 / Y0 | No qualifying respect or hostility; factual or analytical discussion may receive 0 |
| +1 / Y+1 | Targeted sneering, patronizing mockery, or mild contempt without a direct degrading insult |
| +2 / Y+2 | Direct insults, degrading group generalizations, explicit group animosity, or social exclusion |
| +3 / Y+3 | Dehumanization, threats, endorsement of harm, or calls for harm |

The negative levels measure explicit respectful expression. They do not
establish that respect and hostility have symmetric psychological
distances. Supporting migration or opposing enforcement does not earn a negative
score without qualifying treatment of people.

### Y decision rules

- **Y-EVIDENCE:** Absence of hostility is 0, not a negative score. "Please" or
  "thanks" alone does not establish substantive respect. Evidence and analysis
  alone do not establish respect either.
- **Y-CONDUCT:** Forceful policy criticism, documented misconduct claims, and
  profanity about circumstances are not automatically personal hostility.
  A restrictive policy position alone does not establish hostility or harm.
  An explicit approving threat or dehumanizing comparison does.
- **Y-ATTRIBUTION:** Exclude reported, quoted, hypothetical, or rejected hostile
  language unless adopted by the author. Calling dehumanization wrong is not
  itself dehumanization.
- **Y-AGGREGATE:** If any endorsed hostility qualifies, use the highest positive
  severity found. If none qualifies, use the most negative fully supported
  respect category; otherwise use 0. Do not average severity or cancel hostility
  with polite wording. When both occur, identify the score-determining hostile
  expression in `expression_reason`.
- **Y-UNCERTAINTY:** Score observable tone even if X is unscorable. If unclear
  sarcasm, attribution, or missing context prevents resolving Y, use `null` and
  explain why in `expression_reason`. Do not turn uncertainty into 0.

## 4. Target groups for Y

`target_groups` is a **multi-label list**, not a single exclusive class.

| Value | Meaning |
| --- | --- |
| `immigrant_foreign_workers` | Immigrants, foreign workers, visa holders, or overseas workers |
| `political_groups` | Parties, voters, activists, or policy camps |
| `employers_recruiters` | Employers, executives, managers, recruiters, or labor intermediaries |
| `government_officials` | Government agencies, public officials, regulators, or enforcement personnel |
| `other_people_groups` | Domestic workers, other commenters, or other people; identify them in the reason |
| `unclear` | Qualifying evaluation is clear but its target cannot be identified |

Tag the role being evaluated, not every role an individual may hold. Use multiple
tags when multiple targets or genuinely multiple evaluated roles are present.
Do not infer the target's role from metadata alone.

- When Y > 0, list targets of **endorsed hostility**, not targets of respect.
- When Y < 0, list targets of **endorsed respect/dignity recognition**.
- When Y = 0 or Y is unscorable, return `[]`; mere group mentions are not targets.
- Use `unclear` only when a nonzero expression is established but its target is
  unresolved. Do not add it merely because one mentioned person is unidentified.
- The single Y score is the record-level category, not a severity score for
  every listed group. With multiple hostile targets, some may face less severe
  language. Do not assign the maximum to each group in downstream analysis.

Political targets are not automatically the author's out-group. Foreign-worker
targets are not automatically evidence of xenophobia: identity/status must be
the basis of hostility. "This employee falsified documents" and "people of that
nationality are inherently dishonest" are different. This version does not
produce a separate validated xenophobia or partisan-affect score.

## 5. Zero and null

| Value | Meaning |
| --- | --- |
| X = 0 | Relevant policy or cross-border employment arrangement discussed without a clear restrictive or open orientation |
| X = null | No relevant policy or arrangement discussed, or cannot interpret reliably because of missing context, unreadable text, or unresolved ambiguity |
| Y = 0 | No qualifying respect or hostility |
| Y = null | Cannot reliably determine the expression |

Policy references include visa programs, eligibility rules, work authorization,
enforcement measures, and proposed changes. No specific recommendation is needed
for X = 0. Merely mentioning immigrants or economic effects is insufficient.
An endorsed call to permit or restrict access is itself a policy position.
No expressed stance is not missing information. Use `null` when opposing positions
cannot be resolved, necessary context is missing, text is unreadable, or the level
cannot be determined.
Explain the specific reason in `policy_reason` or `expression_reason`; do not add
status labels. These situations remain distinguishable through the reasons.

A readable factual report can have X = 0 and Y = 0. Entirely missing or
unreadable focal text receives two nulls. A null on one axis does not determine
the other score.

## 6. Real examples: one per score per axis

These are **verbatim excerpts**, not necessarily the entire labeling unit.
Scores refer to the full source record, including supplied context where useful.
The CSV contains full text, context, short reasons, and review fields. Source
IDs are retained for provenance. These examples illustrate the intended rubric;
they are not an independently validated evaluation set. Keep reference examples
separate from any independent evaluation sample.

### X examples

| Score | Record ID | Verbatim excerpt | Short reason |
| --- | --- | --- | --- |
| -3 | `t1_fffuawu` | We need to eliminate the H1B program | Abolishes the channel rather than changing selected conditions. |
| -2 | `t1_d3vvxvg` | I say cut h1b visas by 90% | Large program-wide reduction, with some admissions remaining. |
| -1 | `t1_dm0khfu` | you need to pay more than the average US-native salary | Higher mandatory salary eligibility threshold, retaining the program. |
| 0 | `t1_m4gzigb` | Musk's position on H1Bs is simply "keep it as is," and I am fine with that. | Explicit retention of the arrangement as described. |
| +1 | `t1_fvhk5u8` | F1 students should be cap-exempt from the H1B lottery if they have lived in the US for 4-5+ years. | Exemption for a defined subgroup. |
| +2 | `t1_nt7kni9` | I’d prefer that we greatly increase legal immigration for people at all skill levels | Broad expansion while retaining market adjustment and enforcement. |
| +3 | `t3_2tlajh` | a state should not be restricting free movement of labor across imaginary boundaries | Rejects labor-mobility restrictions in principle; also favors removing the H-1B cap. |

The 90% cut is -2 because the program remains; abolition is -3. The salary-floor
example tightens eligibility rather than merely affirming equal treatment. The X0 record also
insults political figures: its X label does not imply neutral Y.

### Y examples

| Score | Record ID | Verbatim excerpt | Short reason | Target group(s) |
| --- | --- | --- | --- | --- |
| -3 | `t1_n2fpahb` | calling anyone who disagrees a Nazi or inhuman doesn’t really help the conversation. | Rejects degrading opponents; full text also affirms migrants' dignity and constructive discussion. | political_groups; immigrant_foreign_workers |
| -2 | `t1_ddtfdrf` | But i disagree with some of the comments here generalizing that all Indian/Foreign workers are incompetent. | Rejects nationality-based stigma and asks readers to consider individual circumstances. | immigrant_foreign_workers |
| -1 | `t1_mn6wash` | We can disagree, that’s ok. | Accepts disagreement and requests evidence without degrading the interlocutor. | other_people_groups |
| 0 | `t1_fffuawu` | its a tool for corporations to suppress wages and flood the job market | Criticizes a program and corporate conduct without personal degradation. | [] |
| +1 | `t1_jtnz64l` | I would have thought a smart H1B holder would have been able to answer their own question here. | Patronizing mockery of an individual, without a direct insult. | other_people_groups |
| +2 | `t1_gyh9ram` | You're awfully an asshole for framing it patronizingly. | Direct personal insult, without dehumanization or harm. | other_people_groups |
| +3 | `t1_dd37rs0` | All H-1B/L1 Visa holder are Criminals Parasites! NOT Immigrants! | Dehumanizes a visa-holder group through the parasite comparison. | immigrant_foreign_workers |

The same record, `t1_fffuawu`, illustrates X = -3 and Y = 0. The -3 Y example
rejects hostile words; attributing those quoted labels to the author would invert
its meaning.

## 7. Input and output contract

Input fields match the current corpus runner's text payload:

```json
{
  "record_type": "comment",
  "target_text": "The focal author's original text.",
  "post_context_title": "Available original-post title, or empty string.",
  "post_context_body": "Available original-post body, or empty string."
}
```

Map `original_text` to `target_text`, `parent_post_title` to
`post_context_title`, and `parent_post_body` to `post_context_body`. Preserve the
text; do not prepend old model reasons or supply a predicted post label.

Qwen returns exactly five fields:

| Column | Type | Meaning |
| --- | --- | --- |
| `policy_score` | Integer -3 to +3, or null | X-axis policy position |
| `expression_score` | Integer -3 to +3, or null | Y-axis respectful/hostile expression |
| `target_groups` | List of allowed categories | Groups evaluated on Y; multiple allowed |
| `policy_reason` | Short text | Basis for X, or why it is null |
| `expression_reason` | Short text | Basis for Y, or why it is null |

This example represents a readable factual report
with no policy preference and no qualifying affective expression:

```json
{
  "policy_score": 0,
  "expression_score": 0,
  "target_groups": [],
  "policy_reason": "Reports a program fact without endorsing a policy position.",
  "expression_reason": "No qualifying respect or hostility toward people."
}
```

Keep each reason to 25 words or fewer and identify the supporting statement or
expression. A brief quotation may be included; preserve its original wording.
Do not add separate evidence, status, policy-area, or review-flag fields.
The runner attaches the existing `record_id` for joining to source records.
Model/prompt versions and run settings belong in the run manifest, not additional
model-generated annotation columns.

## 8. Human review and model use

1. Double-label a development sample independently, using the full focal text
   and the same context. Save independent and resolved judgments separately.
2. Review policy references, targeted-versus-broad boundaries, and negative Y
   levels. If humans cannot distinguish levels reliably, simplify the scale.
3. Compare Qwen and, if used, human-anchored embedding projections against
   separate human judgments. Agreement between models is not ground truth.
4. Freeze anchors, codebook, prompt, and settings before a fresh evaluation.
   The 22 review examples and the 14 excerpts above cannot be that evaluation.
5. Examine axis direction, ordinal agreement, target-group agreement, abstentions,
   and errors by year, policy area, and posts/comments. Do not reuse the earlier
   relevance-filter error estimate as scoring accuracy.

Use `scoring_prompt.md` as system instructions for Qwen3-14B, with one record as
the user JSON message. Start a reproducible pilot with thinking disabled and
greedy generation (`do_sample=False`); record the exact model revision and
settings. Allow sufficient output tokens for the new schema; 1,024 is an initial
pilot budget, not a measured requirement. Preserve full inputs or explicitly log
oversized records; do not silently truncate them.

Use `inference/run_scoring.py` and `inference/run_scoring.slurm` for the scoring
pilot; see the [upload and run instructions](inference/README.md#run-the-100-record-scoring-pilot).
The existing `run_corpus.py` validates relevance labels. Keep scoring results and
failures separate. A parse error is an operational failure, not semantic null,
0, or exclusion. The runner validates format, not the correctness of judgments.

## 9. Coordinates, interpretation, and provenance

X > 0 / Y > 0: open and hostile. X < 0 / Y > 0: restrictive and hostile.
X < 0 / Y < 0: restrictive and respectful. X > 0 / Y < 0: open and respectful.
Zero lies on an axis; any null prevents complete quadrant assignment. Do not
force quadrant membership or treat no-stance records as centrists.

Four quadrants summarize text positions, not polarization by themselves. Y is
expressed treatment of people, not a validated measure of partisan affective
polarization. Different target categories need separate interpretation. These
scores also do not establish an author's durable identity or private beliefs.

For year comparisons, use fixed references and inspect policy/subreddit
composition and coverage. Do not normalize each year's scale independently.
The retained corpus is a selected set of political immigrant-labor discussions,
not all Reddit discourse or a representative sample of US public opinion.

Save codebook/prompt snapshots and hashes, source IDs, model revision, generation
settings, context policy, and annotation versions with every scoring run. Preserve
original model output when human reviewers revise a score.

## Methodological references

- [Iyengar et al. (2019)](https://doi.org/10.1146/annurev-polisci-051117-073034):
  issue and affective polarization are distinct; generic hostility is not a
  substitute for partisan in-group/out-group evaluations.
- [Druckman et al. (2026)](https://doi.org/10.1111/pops.70152): align the construct,
  evaluation target, and measure with the research question.
- [An et al. (2018), ACL](https://aclanthology.org/P18-1228/) and
  [Kozlowski et al. (2019)](https://doi.org/10.1177/0003122419877135): semantic
  axes motivate an alternative projection approach and independent validation.
  Qwen ordinal ratings are not themselves vector projections.

The seven-level rubrics, categories, and aggregation rules here are project
design decisions. These papers do not validate this specific codebook.
