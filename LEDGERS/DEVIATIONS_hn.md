# Deviations log — 261206HN

Each entry is written before the affected analysis runs.

## D-01 (2026-12-06, after coverage check, before any outcome was computed)
Rule D1 (SAP §4) was applied as written. Waves 2020-12 and 2021-06 fail for code 130 (stock ratios to the median 0.855 and 0.875 < 0.90); under "for both services" they are dropped for both 110 and 130. All other waves pass (110 ratios 0.987–1.013; valid IDs ≥ 99.997 %). Because the dropped waves are the first two, no intervals are merged; the series is truncated.
Consequence: the pre-period is k = −4 … −1 (intervals 2021-12→2022-06 … 2023-06→2023-12) instead of −6 … −1; C4 uses k = −4 … −1; S5's placebo interval 2021-12→2022-06 remains available. Primary exits still use "absent in every later available wave".
Note (not a change): the failures reflect growth of home-visit nursing (+41 % over 2020-12→2026-06), which D1's median threshold did not anticipate. A non-confirmatory sensitivity analysis with all 12 waves is reported and labelled as such.
D3: one duplicate (number, service) row per wave in most waves; collapsed as preregistered.
