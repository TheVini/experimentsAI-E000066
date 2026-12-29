| Arm | Accuracy in-schema (%) | Accuracy off-schema (%) | Tool-output tokens (mean) |
|---|---|---|---|
| full | 50.8 | 100.0 | 2975 |
| compact | 50.0 | 100.0 | 2285 |
| projected | 51.7 | 0.0 | 769 |

Validity gate: the full arm answers 50.8% of in-schema probes (required 20% to 95%): **passed**

Confirmatory (in-schema probes; Holm over 2)

| Contrast | Estimate | 95% CI | p | p (Holm) | Confirmed? |
|---|---|---|---|---|---|
| C1 token reduction projected vs full (>= 40%) | 74.2 pp | [74.1, 74.2] | 0 | 0 | yes |
| C2 accuracy projected - full (> -2.0 pp) | 0.8 pp | [-8.3, 11.7] | 0.3061 | 0.3061 | no |

H1 (gate, C1 and C2): **not supported**

Exploratory (uncorrected)

| Contrast | Difference (pp) | 95% CI (pp) |
|---|---|---|
| in-schema compact - full | -0.8 | [-2.5, +0.0] |
| in-schema projected - compact | +1.7 | [-8.3, +12.5] |
| off-schema projected - full (probe level) | -100.0 | n/a |
| off-schema compact - full (probe level) | +0.0 | n/a |

By question type, accuracy (%)

| Type | full | compact | projected |
|---|---|---|---|
| max_size | 54 | 54 | 42 |
| count_failed | 67 | 67 | 58 |
| owner_of | 100 | 100 | 100 |
| latest_updated | 12 | 12 | 33 |
| tag_urgent | 21 | 17 | 25 |
| url_of | 100 | 100 | 0 |
| region_of | 100 | 100 | 0 |
