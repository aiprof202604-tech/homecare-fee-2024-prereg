# Statistical analysis plan (preregistration) — 261206HN v1

**Working title.** A fee cut next door: exits and entries of home-visit nursing and home-help agencies around Japan's 2024 long-term-care fee revision.

**Author.** Hiroyuki Tajima (ORCID 0000-0003-3817-4455). Written with AI assistance (Anthropic Claude); all decisions are the author's.

**Status at the time of this commit.** No establishment record (data row) of any wave listed below has been downloaded or opened. Only (i) the MHLW open-data web page, (ii) HTTP HEAD responses (status and size) of the 24 files, and (iii) the header line (column names) of the 2026-06 home-visit-nursing file have been read. The commit timestamp of this file is the preregistration time.

## 1. Policy facts the design rests on (primary source)

Source: MHLW, "令和６年度介護報酬改定における改定事項について" (https://www.mhlw.go.jp/content/12300000/001230329.pdf, accessed 2026-12-06, SHA-256 752f6ee5…dc13e42).

- Home help (訪問介護, service code 110): base fees were cut, e.g. personal care 20–30 min 250 → 244 units, household help 20–45 min 183 → 179 units (PDF p. 165). Effective 2024-04-01.
- Home-visit nursing (訪問看護, service code 130): base fees rose marginally, e.g. station visit 30–60 min 821 → 823 units (PDF p. 167). Effective 2024-06-01 (PDF: "６月１日施行とするサービス • 訪問看護").
- Both changes fall inside the same semiannual observation interval (2023-12 → 2024-06), which is defined as event time 0.

The contrast is therefore a cut (110) versus an approximately flat fee (130) at the same date, in two home-based services that share the same disclosure system, the same reporting calendar and the same file-format changes.

## 2. Data

Ministry of Health, Labour and Welfare, 介護サービス情報公表システム open data (https://www.mhlw.go.jp/stf/kaigo-kouhyou_opendata.html). Twelve semiannual snapshots ("YYYY年M月末時点"), 2020-12 to 2026-06, for codes 110 and 130. The manifest (wave → URL, HEAD size) is `LEDGERS/manifest.json`, built by `code/hn_manifest.py`. The 2020-12 file for code 130 carries the suffix `_s`; its meaning is unknown and is handled by rule D1 below.

Unit: establishment-service, identified by 事業所番号 (establishment number) within service code. Corporation: 法人番号 (corporate number).

## 3. Definitions (fixed before data are opened)

- Stock N(s,t): distinct valid establishment numbers of service s in wave t. Valid = 10 characters after stripping whitespace and full-width digits normalised; rows with invalid numbers are counted and excluded.
- Exit in interval (t → t+1): present at t, absent at t+1. **Primary exit** additionally requires absence in every later available wave ("permanent exit"); for the last interval (2025-12 → 2026-06) only the simple definition exists, and that interval is excluded from the primary estimand but reported.
- Entry in interval (t → t+1): absent in every earlier wave, present at t+1. Re-appearances are counted separately as re-entries.
- Hazards: exit share E(s,k) = exits / N(s,t); entry rate A(s,k) = entries / N(s,t).
- Event time k: interval 2023-12 → 2024-06 is k = 0; pre-period k = −6 … −1 (6 intervals from 2020-12); post-period k = 1 … 4.

## 4. Coverage and quality rules (applied before any outcome is computed)

- D1 Wave usability: a wave enters only if, for both services, N(s,t) ≥ 0.90 × the median of N(s,·) over all waves and ≥ 99 % of rows carry a valid establishment number. A failing wave is dropped and the two adjacent intervals are merged into one, recorded as a deviation.
- D2 Prefecture completeness: an interval is computed only over prefectures that appear with ≥ 1 establishment of that service in both waves; prefectures missing in a wave are listed.
- D3 Duplicates: duplicate (number, service) rows within a wave are collapsed; their count is reported.

## 5. Confirmatory hypotheses and estimands

All tests two-sided; inference is a prefecture cluster bootstrap (47 prefectures resampled with replacement, 2,000 replicates, seed 261206), 99 % percentile intervals. A hypothesis is "supported" only if its 99 % interval excludes 0 in the stated direction; otherwise it is reported as not supported, with the point estimate.

- **C1 (primary, exits).** DiD_exit = [mean E(110, k=0…3) − mean E(110, k=−6…−1)] − [mean E(130, k=0…3) − mean E(130, k=−6…−1)], in percentage points per half-year, using primary (permanent) exits. Expected sign: > 0.
- **C2 (entries).** DiD_entry defined the same way with A(s,k), k = 0…4 post. Expected sign: < 0.
- **C3 (nursing stock).** Change in the semiannual net growth rate of home-visit nursing, (A − E)(130), post (k = 0…4) minus pre. No directional expectation; reported with its 99 % interval. This is the nursing-facing result: whether the nursing side kept growing while home help contracted.
- **C4 (pre-trend validity).** Event-study coefficients for k = −6 … −1 relative to k = −1 of the 110 − 130 difference in E. The DiD in C1 is labelled "credible" only if the maximum absolute pre-period coefficient is < 0.5 × |C1|; otherwise C1 is reported as descriptive.

## 6. Secondary (preregistered, not confirmatory)

- S1 Operator size: C1 within (a) corporations running exactly one establishment of that service at t versus (b) two or more (counted by 法人番号 within service and wave; missing corporate number → its own category, reported).
- S2 Ownership: C1 within for-profit corporations (法人名 containing 株式会社, 有限会社, 合同会社, 合資会社 or 合名会社) versus others.
- S3 Co-located pairs: among establishment numbers offering both 110 and 130 at t, the share that drops 110 while keeping 130 at t+1, pre versus post.
- S4 Municipal substitution: across municipalities (code 都道府県コード又は市町村コード), correlation between post-period change in 110 stock and in 130 stock.
- S5 Placebo date: C1 recomputed with a false event at interval 2021-12 → 2022-06 using pre-period data only.

## 7. What would change the conclusions (stated in advance)

- If C4 fails, no causal language is used for C1/C2.
- If D1 drops two or more waves, the paper reports descriptive trends only.
- Any change to definitions, rules or code after data are opened is logged in `LEDGERS/DEVIATIONS_hn.md` before the affected analysis runs, with the reason.

## 8. Software

Python 3 (pandas, numpy). Code in `code/`; runs are resumable (per-wave parsed caches), parallel (download and parsing per wave) and print progress.
