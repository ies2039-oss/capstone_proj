# October 17 extraction review and initial EDA

Reviewed locally on October 20, 2026. Raw exports were not modified.
Both original posts and comments exports were read in full on this run.
Reproduce summaries with `/opt/miniconda3/bin/python3 dataset/initial_eda.py`.
Detailed results are in `summary.json` beside this report.
This report is written separately; the script regenerates the JSON only.
The summaries include all communities, including halo and UKPersonalFinance;
no relevance or community filtering was applied.

## Verdict

The documented Boolean grouping is internally consistent, but this is a broad
candidate corpus, not a verified set of records about workers entering the US.
File integrity and topic relevance are separate questions.

The implemented selection is:

```text
(labor/migration OR work-visas/sponsorship
 OR (enforcement AND immigration AND employment)
 OR (international-student AND student-employment)) AND US-context
```

The query in the notes agrees with the manifest. All 88 keyword-group pairs in
the keyword CSV agree with the manifest, without duplicate pairs. The extraction
code is not supplied: downloader behavior and backend query interpretation cannot
be independently verified from the narrative and manifest alone.

## Confirmed selection problems

1. H2A and H2B appear as alternatives in BOTH topic and US-context groups. A
   single ambiguous occurrence can satisfy both conditions. This also applies
   structurally to H1B, although the examples below concern H2A/H2B.
2. Confirmed false positive: r/halo post `1fcwq2`, titled "Alright, how about
   this... If H2A came out for 360 would you purchase it?", concerns Halo 2
   Anniversary. Other inspected Halo posts also concern the game.
3. Confirmed false positive: r/UKPersonalFinance post `3nxwyk`, "Cash ISA + H2B
   ISA Advice?", concerns a UK Help to Buy savings account. Other inspected
   posts concern the same product. There are 2,341 r/halo posts and 678
   r/UKPersonalFinance posts in the export; these counts flag review priorities,
   not a claim that every record in either subreddit is irrelevant.
4. ICE, America, and American are ambiguous US-context alternatives. Enforcement
   terms must co-occur with immigration/employment only in the enforcement
   branch; the outer US group does not impose that condition on other branches.
5. Quoted terms are documented as potentially nonadjacent matches. Do not treat
   them as exact phrases or reproduce backend selection with literal substring
   matching and call discrepancies errors.

## Coverage and interpretation

- The scope includes undocumented workers, enforcement connected to employment,
  and workers already in the US, not only people entering for employment.
- OPT/CPT abbreviations require international-student wording AND a US-context
  term through the student branch. A relevant F-1/OPT-only question can be missed.
  Full expanded practical-training phrases have a separate work-visa route.
- The query lacks explicit L-1, O-1, TN, E-3, employment-green-card, and H-4 EAD
  branches. Some such records may qualify through other wording, but coverage
  is not assured. These terms were in the earlier proposed broader keyword set.
- Posts and comments match independently; they are not complete discussions.
- Matching records stop August 31, 2026. This does not prove archive-wide
  completeness through that date or establish why later records are absent.
- No score/subreddit/author restrictions are documented. Changes over time may
  reflect archive coverage, Reddit growth, query composition, and events.
- Comments recovery windows overlap and deduplicate by ID, which is sensible
  if dates are inclusive as documented. Recovery new-row counts sum to the
  declared final count, but this alone does not prove no rows were missed.

## Initial EDA: verified available posts

| Measure | Result |
| --- | --- |
| Posts | 109,833 |
| Dates | October 25, 2005–August 31, 2026 UTC |
| Duplicate IDs / invalid dates / out-of-range dates | 0 / 0 / 0 |
| SHA-256, row count, date bounds, yearly counts vs manifest | All match |
| Empty selftext | 35,684 (titles remain available) |
| Empty combined title/body | 0 |
| Median / 90th / 99th percentile text characters | 213 / 939 / 2,862 |
| Median / 90th / 99th percentile score | 1 / 12 / 410 |
| Missing subreddit / author | 29 / 1 |

Recent yearly counts: 2023 = 7,768; 2024 = 18,572; 2025 = 29,759;
2026 through August = 16,711. Do not compare partial 2026 as a full year.
September 2025 has 6,847 posts, the largest observed monthly count; investigate
its content before attributing the spike to any event.

Top post communities: r/h1b (32,056), r/immigration (6,032), r/usvisascheduling
(3,894), r/USCIS (3,391), and r/H1BVisaSlots (2,668). Visa-related communities
are prominent in posts, but practical-help vs policy vs experience discussion
has not been labeled. The corpus should not be treated as representative public
opinion. Scores are strongly skewed, so medians/percentiles are more useful than
means alone.

## Initial EDA: verified comments

The actual compressed comments file was retrieved through Git LFS and read in
full. Its decompressed checksum matches the extraction manifest. No older
`data/` exports were substituted.

| Measure | Result |
| --- | --- |
| Comments | 1,550,118 |
| Dates | February 16, 2006–August 31, 2026 UTC |
| Duplicate IDs / invalid dates / out-of-range dates | 0 / 0 / 0 |
| SHA-256, row count, date bounds, yearly counts vs manifest | All match |
| Empty body / exact deleted-or-removed body markers | 0 / 0 |
| Empty exported fields across all columns | 0 |
| Median / 90th / 99th percentile text characters | 652 / 3,469 / 9,355 |
| Median / 90th / 99th percentile score | 1 / 12 / 92 |
| Distinct author strings, including any placeholder values | 634,812 |

"Empty" means an empty exported field, not a semantic missingness classifier.
Whitespace-only combined text is counted separately and also has zero rows.
Nonempty placeholder strings are not automatically treated as missing metadata.

| Year | Posts | Comments |
| --- | --- | --- |
| 2023 | 7,768 | 112,124 |
| 2024 | 18,572 | 210,102 |
| 2025 | 29,759 | 366,240 |
| 2026 through August | 16,711 | 176,860 |

The largest observed comment month is January 2025, with 58,341 records.
This differs from the September 2025 post peak. These are descriptive counts;
neither spike has been attributed to an event or adjusted for archive coverage.

| Leading comment community | Comments |
| --- | --- |
| h1b | 77,903 |
| politics | 64,015 |
| immigration | 40,155 |
| halo | 36,949 |
| AskReddit | 26,462 |
| worldnews | 25,181 |
| news | 24,204 |
| cscareerquestions | 24,078 |
| USCIS | 20,185 |
| IWantOut | 16,286 |

The comment mix includes both visa-related and general discussion communities.
The 36,949 halo comments identify a substantial review/exclusion priority given
the confirmed H2A ambiguity in posts. Community counts are not manual relevance
labels or an overall false-positive estimate. The previous post examples remain
the directly inspected evidence; comment relevance was not manually audited.

Comments are longer than posts at all three reported character percentiles.
Scores have the same median and 90th percentile, but comments have a lower 99th
percentile. These are exported score snapshots, not engagement rates normalized
by age or community. Post-context join coverage was not computed by this script.

### Runtime note

The system Python 3.9 CSV reader stopped on a NUL character in the comments.
The complete run used Conda Python 3.14.8, which read the original file without
stripping or replacing characters. NUL frequency and affected records were not
quantified. This is a downstream text-cleaning consideration, not evidence of a
checksum mismatch or a failed completed parse.

## Recommended next analysis

Keep raw files immutable. Use the existing `small_pilot/inclusion_rule.md` to
label topic and geography separately on a stratified random sample, including
H2A/H2B, enforcement, student employment, year, and record type. Report relevance
rates by stratum; apply sampling weights for an overall estimate if strata are
sampled disproportionately. Do not infer a corpus-wide precision rate from the
targeted false-positive examples above.

For a future extraction, require immigration/visa/employment meaning around
ambiguous program abbreviations and use independent US evidence where needed.
Add student-work and missing employment pathways as explicit branches. Preserve
this extraction as a versioned candidate corpus and record a new query for any
re-extraction. Validate search behavior against examples before scaling up.
