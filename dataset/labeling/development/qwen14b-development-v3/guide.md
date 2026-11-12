# Relevance labeling guide

Version: 1.1 — 2026-10-20

## Purpose and unit of labeling

This guide filters posts and comments about **international labor in a US context**. Immigration alone is insufficient; a meaningful foreign/immigrant labor connection is required.

- Label only **topic relevance** and **US relevance**, not stance, sentiment, or hostility. Any viewpoint can qualify.
- **Posts:** Judge the title and available body.
- **Comments:** Judge the comment, using supplied post title/body to clarify meaning. A relevant post does not automatically make its comments relevant.

## 1. Topic relevance

Assign one `topic_label`:

| Label | Rule |
|---|---|
| `relevant` | The record substantively discusses foreign, immigrant, migrant, undocumented, or guest workers; labor migration; work visas or employment-based immigration; employer immigration sponsorship; international-student employment; or immigration enforcement connected to employment. |
| `irrelevant` | The record clearly concerns another topic, or discusses immigration without a labor/employment connection. Unrelated keyword matches also belong here. |
| `uncertain` | The available text does not establish whether the record concerns an included topic. Do not guess from keywords alone. |

- **Scope:** Include entry into US employment and subsequent work experiences, hiring, wages, conditions, protections, work authorization, employer obligations, and labor-market effects tied to immigration or migrant workers.
- **Practical questions:** Eligibility, applications, sponsorship, and job searches qualify without political opinions.
- **Student employment:** Include OPT/CPT, paid internships, work authorization, and employment transitions. Admissions, tuition, and student life alone do not qualify.
- **General labor law:** Exclude when no immigration or migrant-worker connection is established.

**Offshore outsourcing:** Exclude outsourcing or offshoring alone, including moving jobs abroad or hiring overseas contractors without migration. Include a substantive connection to migrant workers, labor migration, or work-visa policy—for example, comparing offshore hiring with hiring H-1B workers in the US. International trade or foreign manufacturing alone is outside scope.

## 2. US relevance

Assign one `us_label` independently of the topic label:

| Label | Rule |
|---|---|
| `US` | The substantive geographic context is the United States: its policies, institutions, workers, employers, or labor-market consequences. |
| `mixed` | The record substantively discusses both the US and another country or countries, including comparisons involving the US. |
| `other` | The substantive geographic context is exclusively outside the US. An incidental US mention does not make it eligible. |
| `unclear` | Available text and supplied context do not establish the relevant geography. |

- **Eligible geography:** `US` and `mixed`, when US discussion is substantive. Passing mentions are insufficient.
- **Visa acronyms:** Interpret them in context. A clearly identified US immigration program can establish geography without another US keyword.
- **Ambiguous terms:** Interpret America, us, ICE, OPT, and CPT in context.
- **No inferred location:** Do not infer geography from nationality, username, subreddit, or the extraction query.

## 3. Combine the labels

Human labels are categorical judgments, not model confidence scores. Derive `filter_decision` as follows:

| Decision | Rule |
|---|---|
| `keep` | `topic_label = relevant` and `us_label` is `US` or `mixed`. |
| `exclude` | `topic_label = irrelevant` or `us_label = other`, even if the other criterion is uncertain. |
| `uncertain` | All remaining combinations: neither criterion clearly fails, but at least one cannot be established. |

For example, a clearly irrelevant US immigration story is excluded; a clearly relevant work-visa question with unknown geography remains uncertain. Preserve both criterion labels so the reason for each decision remains traceable.

## 4. Ambiguous cases and context

- **Short replies:** Use supplied post context only when the reply meaningfully responds to it. “Does that visa let me change employers?” can be relevant under an H-1B post. “Nice photo” is irrelevant even under that post. A bare “yes” without an identifiable referent is uncertain.
- **Missing or deleted text:** Mark topic `uncertain` when the target record has no usable text, unless an available post title establishes the post's topic. A relevant parent post alone does not establish a deleted comment's content. Assign geography from available evidence or use `unclear`; note the missing text in the reason.
- **Unavailable context:** If no matching post is supplied, judge the comment alone. Missing context does **not** automatically mean `uncertain`; use it only when available evidence cannot resolve the label. Do not reconstruct threads or assume linked-page contents.
- **Reply hierarchy:** Supplied context is the original post, not necessarily the immediate parent comment. Even with post context, an unresolved referent such as “that” may require uncertainty.
- **Enforcement and status:** Require a **meaningful connection to immigrant labor**: workplace raids, employment verification, deportation affecting workers, or DACA work authorization. General immigration enforcement, officers' job duties, and “job” meaning responsibility do not qualify by themselves. Incidental employment words are insufficient. Use `irrelevant` for clearly out-of-scope content and `uncertain` when the connection cannot be resolved.
- **Multiple topics:** Include when an in-scope topic receives a meaningful statement or question, even if the record also discusses other subjects. Incidental mentions do not qualify.
- **Quotations, jokes, and sarcasm:** Judge the subject being discussed. Do not decide relevance based on whether a claim is true, polite, serious, or endorsed by the author. Use uncertainty if the subject cannot be resolved.
- **Language:** Do not mark unfamiliar-language text irrelevant. Use a reviewer who can understand it or a documented translation; otherwise record the limitation and use unresolved labels as appropriate.

## 5. Worked examples

The following examples are illustrative, not records from the corpus. Quoted text is the target record unless context is explicitly supplied.

| Text / supplied context | `topic_label` | `us_label` | Decision | Reason |
|---|---|---|---|---|
| “Can I change US employers while on H-1B?” | `relevant` | `US` | `keep` | Practical work-visa question; no opinion required. |
| “H-1B hiring helps US firms fill vacancies.” | `relevant` | `US` | `keep` | US work-visa hiring is in scope. |
| “H-1B hiring hurts wages for US workers.” | `relevant` | `US` | `keep` | Same relevance criteria regardless of viewpoint. |
| “Can international students work on campus in the United States?” | `relevant` | `US` | `keep` | International-student employment. |
| “The immigration raid left this US farm without workers.” | `relevant` | `US` | `keep` | Enforcement has an explicit employment connection. |
| “The US should change its asylum application process.” | `irrelevant` | `US` | `exclude` | Immigration without a labor/employment connection. |
| “US overtime rules should cover all salaried employees.” | `irrelevant` | `US` | `exclude` | Labor law without an immigration or migrant-worker connection. |
| “How do Canada's work permits compare with H-1B visas in the US?” | `relevant` | `mixed` | `keep` | Substantive comparison involving the US. |
| “How can I get sponsorship for a job in Germany?” | `relevant` | `other` | `exclude` | Employment immigration exclusively outside the US. |
| “Can my employer sponsor my work visa?” No location or context supplied. | `relevant` | `unclear` | `uncertain` | Topic is clear; country is not. |
| “Our US company moved its software work offshore.” | `irrelevant` | `US` | `exclude` | Offshoring alone is outside scope. |
| “Will stricter H-1B rules push US employers to hire offshore instead?” | `relevant` | `US` | `keep` | Offshoring is directly connected to US work-visa policy. |
| “The ice machine at my American workplace broke.” | `irrelevant` | `US` | `exclude` | Unrelated keyword match. |
| Comment: “Does that permit allow paid internships?” Post: “US international students and OPT.” | `relevant` | `US` | `keep` | Supplied context resolves the student-employment question. |
| Comment: “[deleted]” Post: “US international students and OPT.” | `uncertain` | `US` | `uncertain` | Post establishes thread geography, but comment content is unavailable. |

**Corpus examples: incidental employment wording.** These excerpts illustrate topic judgments; use the complete target and supplied context when labeling. They are not a random sample or a prevalence estimate.

| Source | Excerpt | Topic judgment |
|---|---|---|
| [IAmA, c0daezu](https://www.reddit.com/r/IAmA/comments/9lju1/_/c0daezu/) | “It is not my job to check their status, that is ICE.” | `irrelevant`: “job” means responsibility, not immigrant employment. |
| [todayilearned, c8vjkzc](https://www.reddit.com/r/todayilearned/comments/1aa9hl/_/c8vjkzc/) | “as an immigration officer for ICE, recognizing accents and nationalities” | `irrelevant`: discusses an officer's duties, not immigrant labor. |
| [ProtectAndServe, cajp32j](https://www.reddit.com/r/ProtectAndServe/comments/1gedqg/_/cajp32j/) | “That would hurt my job in so many ways. Immigrant community members would stop calling for serious crimes that occur.” | `irrelevant`: discusses policing and community trust, without an immigrant-employment connection. |

## 6. Labeling record and disagreement handling

Record at least `record_id`, the displayed text/context, `topic_label`, `us_label`, and a short `reason`. Preserve whether parent-post context was available. Derive `filter_decision` using the rules above. Reasons should identify the subject, geographic evidence, or missing information—not the author's political position.

- **Label independently of model predictions** to avoid anchoring.
- Double-label a shared subset before resolving disagreements. Discuss each criterion separately; preserve unresolved uncertainty.
- Version rule changes and revisit affected labels.
- Keep held-out test examples separate from development; refine the guide using development examples only.
