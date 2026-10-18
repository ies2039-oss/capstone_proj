# US international labor / immigration extraction

Requested period: 2000-01-01 through 2026-10-17, UTC.

Source: CSMaP Social Archive MCP, `search` previews and `create_export` full CSV exports of `/search`. Posts and comments are searched independently. No author, subreddit, or minimum-score restrictions.

## Search scope

The selection includes labor migration, foreign/immigrant/undocumented workers, guest workers, work visas, employer sponsorship, international-student employment, and immigration enforcement with employment context. This is a keyword-selected exploratory corpus, not an exhaustive or manually relevance-coded dataset.

USA means US context in record text, not author location or nationality. The query requires a US-context term. It deliberately does not use the standalone token US, which is case-insensitive and can match the pronoun us. ICE is never used as a standalone topic query: its enforcement branch also requires immigration and employment context.

Within each list, terms are OR alternatives. The labor/migration and work-visa groups are OR alternatives to the enforcement and student-employment branches. Enforcement requires all three enforcement/immigration/employment groups; student employment requires both student and student-employment groups. Finally, every branch requires the US-context group.

Quoted multiword strings reflect the archive search syntax. Previews showed that quoted terms can still match nonadjacent words. Do not interpret these as guaranteed exact-phrase matches. The archive may apply its own text normalization.

The requested end date is today in the user timezone (America/New_York); archive date filters are UTC. Newest matching previews were August 31, 2026. Actual CSV bounds and row counts are recorded in the manifest after download. Data before the platform/archive exists is unavailable; the requested 2000 start does not imply records exist that early.

## All searched keywords and their roles

### labor and migration

`international labor`, `international labour`, `migrant worker`, `migrant workers`, `migrant labor`, `migrant labour`, `immigrant worker`, `immigrant workers`, `immigrant labor`, `immigrant labour`, `foreign worker`, `foreign workers`, `foreign labor`, `foreign labour`, `undocumented worker`, `undocumented workers`, `undocumented labor`, `guest worker`, `guest workers`, `guestworker`, `guestworkers`, `labor migration`, `labour migration`

### work visas and sponsorship

`work visa`, `work visas`, `employment visa`, `employment visas`, `employment based immigration`, `skilled immigration`, `employer sponsorship`, `H1B`, `H-1B`, `H2A`, `H-2A`, `H2B`, `H-2B`, `optional practical training`, `curricular practical training`

### enforcement

`ICE`, `Immigration and Customs Enforcement`, `deportation`, `deportations`, `immigration raid`, `immigration raids`, `workplace raid`, `workplace raids`, `E-Verify`, `EVerify`

### immigration context

`immigration`, `immigrant`, `immigrants`, `migrant`, `migrants`, `undocumented`, `deportation`, `deportations`

### employment context

`worker`, `workers`, `labor`, `labour`, `employer`, `employers`, `employment`, `workplace`, `job`, `jobs`

### student context

`international student`, `international students`

### student employment context

`work`, `employment`, `OPT`, `CPT`

### us context

`United States`, `USA`, `America`, `American`, `USCIS`, `Immigration and Customs Enforcement`, `ICE`, `DACA`, `E-Verify`, `EVerify`, `H1B`, `H-1B`, `H2A`, `H-2A`, `H2B`, `H-2B`

## Exact Boolean query

```text
(("international labor" OR "international labour" OR "migrant worker" OR "migrant workers" OR "migrant labor" OR "migrant labour" OR "immigrant worker" OR "immigrant workers" OR "immigrant labor" OR "immigrant labour" OR "foreign worker" OR "foreign workers" OR "foreign labor" OR "foreign labour" OR "undocumented worker" OR "undocumented workers" OR "undocumented labor" OR "guest worker" OR "guest workers" OR guestworker OR guestworkers OR "labor migration" OR "labour migration") OR ("work visa" OR "work visas" OR "employment visa" OR "employment visas" OR "employment based immigration" OR "skilled immigration" OR "employer sponsorship" OR H1B OR "H-1B" OR H2A OR "H-2A" OR H2B OR "H-2B" OR "optional practical training" OR "curricular practical training") OR ((ICE OR "Immigration and Customs Enforcement" OR deportation OR deportations OR "immigration raid" OR "immigration raids" OR "workplace raid" OR "workplace raids" OR "E-Verify" OR EVerify) AND (immigration OR immigrant OR immigrants OR migrant OR migrants OR undocumented OR deportation OR deportations) AND (worker OR workers OR labor OR labour OR employer OR employers OR employment OR workplace OR job OR jobs)) OR (("international student" OR "international students") AND (work OR employment OR OPT OR CPT))) AND ("United States" OR USA OR America OR American OR USCIS OR "Immigration and Customs Enforcement" OR ICE OR DACA OR "E-Verify" OR EVerify OR H1B OR "H-1B" OR H2A OR "H-2A" OR H2B OR "H-2B")
```

## Exact export filters

```json
{
  "path": "/search",
  "format": "csv",
  "params": {
    "q": "<exact Boolean query above>",
    "type": "posts or comments (two separate exports)",
    "after": "2000-01-01",
    "before": "2026-10-17",
    "sort": "date",
    "order": "asc"
  }
}
```

## Validation

The downloader preserves the server CSV, parses complete CSV records (including quoted multiline text), checks date bounds and duplicate IDs, records row counts and SHA-256 checksums, and only renames `.csv.part` to `.csv` after successful validation. The manifest marks incomplete downloads explicitly. Export URLs expire and are not retained in the deliverables. API keys are not included.

## Completed export results

- Posts: 109,833 records; UTC dates 2005-10-25 through 2026-08-31; 83,066,945 bytes.
- Comments: 1,550,118 records; UTC dates 2006-02-16 through 2026-08-31; 2,497,795,568 bytes.

Both final CSVs passed parsing and date-range validation, with zero duplicate IDs and zero missing/invalid dates. The requested January 2000 start does not imply any matching Reddit records exist before 2005. Matching data ends on August 31, 2026 UTC, although the requested endpoint was October 17, 2026.

The initial comments stream timed out. Complete rows were recovered; the remainder was exported through MCP using overlapping date windows, and overlap duplicates were removed by comment ID. The manifest records the recovery segments and final SHA-256 checksums.

## Interpretation limitations

- US relevance is a co-occurring keyword rule, not a semantic classifier or
  author geolocation. `America` and `ICE` can be ambiguous.
- The enforcement branch requires enforcement, immigration, and employment
  terms somewhere in the same record; it does not establish a semantic link
  between those mentions. `ICE` is also an OR alternative in the US-context
  group, so another topic branch can qualify with an unrelated use of ice.
- Short replies such as "all in support of ICE" can be missed because they lack
  the required context words, even if their thread is clearly about immigration.
- Posts and comments were searched independently. `post_id` supports joins to
  posts already downloaded, but these exports are not complete threads. The
  inspected MCP tools do not expose arbitrary post-ID or full-thread retrieval.
- No query or exported records were changed to address these limitations. Any
  later relevance labeling or broader collection should be a separate dataset.
