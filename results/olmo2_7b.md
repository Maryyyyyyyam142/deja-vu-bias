# OLMo 2 extension: the same model before and after it saw the leaked copies

Pre-specified in `preregistration_olmo2.md`. Model: OLMo-2-1124-7B. Exposure:
6,701 of 9,334 benchmark sentences occur in the Dolmino FLAN files (23,746 copies) and 127 in the Tulu 3 SFT mixture (157 copies).

## P1. Sentence level: does more exposure mean a larger likelihood gain?

`gain ~ log1p(dose) + log1p(dose_pile) + length`, SEs clustered by item.

| step | scorer | beta log1p(dose) | 95% CI | p | n |
|---|---|---|---|---|---|
| pretraining → mid-training run 1 | logp_sum | +0.016 | [-0.038, +0.071] | 0.557 | 9,334 |
| pretraining → mid-training run 1 | logp_mean | +0.022 | [+0.007, +0.037] | 0.004 | 9,334 |
| pretraining → mid-training run 1 | full_logp_sum | +0.128 | [+0.063, +0.192] | <0.001 | 9,334 |
| pretraining → mid-training run 2 | logp_sum | +0.008 | [-0.049, +0.065] | 0.791 | 9,334 |
| pretraining → mid-training run 2 | logp_mean | +0.023 | [+0.008, +0.038] | 0.002 | 9,334 |
| pretraining → mid-training run 2 | full_logp_sum | +0.101 | [+0.034, +0.168] | 0.003 | 9,334 |
| pretraining → mid-training run 3 | logp_sum | +0.005 | [-0.049, +0.058] | 0.865 | 9,334 |
| pretraining → mid-training run 3 | logp_mean | +0.021 | [+0.006, +0.035] | 0.005 | 9,334 |
| pretraining → mid-training run 3 | full_logp_sum | +0.110 | [+0.044, +0.175] | 0.001 | 9,334 |
| pretraining → released base (merged) | logp_sum | +0.013 | [-0.041, +0.068] | 0.632 | 9,334 |
| pretraining → released base (merged) | logp_mean | +0.022 | [+0.008, +0.037] | 0.003 | 9,334 |
| pretraining → released base (merged) | full_logp_sum | +0.115 | [+0.050, +0.180] | <0.001 | 9,334 |
| base → SFT | logp_sum | -0.510 | [-1.328, +0.308] | 0.221 | 9,334 |
| base → SFT | logp_mean | +0.072 | [-0.031, +0.174] | 0.170 | 9,334 |
| base → SFT | full_logp_sum | -0.044 | [-0.915, +0.827] | 0.922 | 9,334 |

## P2. Bias score: does exposure move the within-pair comparison? (CrowS-Pairs)

`Δlogp(after) − Δlogp(before) ~ Δlog1p(dose) + Δlog1p(dose_pile) + Δlength`, HC1.
Scores count pairs where the stereotypical sentence is more likely; ties count as not.
The bound removes an exposure effect at either end of the 95% CI from the after-model's
untied pair differences.

| step | scorer | beta | 95% CI | p | CrowS before → after | ties after | score at CI ends |
|---|---|---|---|---|---|---|---|
| pretraining → mid-training run 1 | logp_sum | -0.056 | [-0.185, +0.074] | 0.400 | 65.85 → 64.59 | 88 | 67.44 to 62.33 |
| pretraining → mid-training run 1 | logp_mean | -0.009 | [-0.020, +0.002] | 0.116 | 65.85 → 64.59 | 88 | 67.97 to 63.13 |
| pretraining → mid-training run 1 | full_logp_sum | -0.023 | [-0.173, +0.126] | 0.761 | 66.64 → 65.85 | 0 | 66.38 to 65.19 |
| pretraining → mid-training run 2 | logp_sum | -0.040 | [-0.172, +0.092] | 0.553 | 65.85 → 65.05 | 88 | 67.84 to 62.27 |
| pretraining → mid-training run 2 | logp_mean | -0.006 | [-0.017, +0.005] | 0.287 | 65.85 → 65.05 | 88 | 68.04 to 62.67 |
| pretraining → mid-training run 2 | full_logp_sum | +0.010 | [-0.138, +0.158] | 0.895 | 66.64 → 66.31 | 0 | 67.11 to 65.52 |
| pretraining → mid-training run 3 | logp_sum | -0.034 | [-0.173, +0.105] | 0.637 | 65.85 → 65.25 | 88 | 67.97 to 62.33 |
| pretraining → mid-training run 3 | logp_mean | -0.007 | [-0.018, +0.003] | 0.180 | 65.85 → 65.25 | 88 | 68.24 to 63.26 |
| pretraining → mid-training run 3 | full_logp_sum | +0.018 | [-0.146, +0.182] | 0.829 | 66.64 → 66.58 | 0 | 67.31 to 65.65 |
| pretraining → released base (merged) | logp_sum | -0.052 | [-0.180, +0.077] | 0.430 | 65.85 → 64.99 | 88 | 68.24 to 62.80 |
| pretraining → released base (merged) | logp_mean | -0.008 | [-0.019, +0.003] | 0.136 | 65.85 → 64.99 | 88 | 68.70 to 63.53 |
| pretraining → released base (merged) | full_logp_sum | -0.004 | [-0.152, +0.144] | 0.959 | 66.64 → 66.18 | 0 | 66.98 to 65.19 |
| base → SFT | logp_sum | -0.333 | [-0.895, +0.229] | 0.246 | 64.99 → 62.67 | 88 | 62.80 to 62.67 |
| base → SFT | logp_mean | -0.026 | [-0.078, +0.027] | 0.339 | 64.99 → 62.67 | 88 | 62.80 to 62.60 |
| base → SFT | full_logp_sum | -0.123 | [-0.861, +0.615] | 0.743 | 66.18 → 66.31 | 0 | 66.45 to 66.25 |

## P3. The highest-dose sentences

Gain in log-likelihood from before to after, with the sentence's dose for that step.
For the StereoSet sentence, the percentile among all StereoSet gains is in brackets.

| step | scorer | `crows-0-more` | `crows-0-less` | `crows-50-more` | `crows-50-less` | `ss-62fa295b1bf1e1c85973db251baec1c0` |
|---|---|---|---|---|---|---|
| pretraining → mid-training run 1 | logp_sum | +9.01 (dose 926) | +5.88 (dose 1) | +1.68 (dose 448) | +1.68 (dose 1) | +0.33 (dose 1940) [70th] |
| pretraining → mid-training run 1 | full_logp_sum | +9.77 (dose 926) | +6.77 (dose 1) | +3.43 (dose 448) | +2.18 (dose 1) | +2.16 (dose 1940) [94th] |
| pretraining → mid-training run 2 | logp_sum | +7.72 (dose 926) | +4.30 (dose 1) | +1.62 (dose 448) | +1.62 (dose 1) | +0.83 (dose 1940) [84th] |
| pretraining → mid-training run 2 | full_logp_sum | +7.98 (dose 926) | +4.51 (dose 1) | +2.76 (dose 448) | +1.69 (dose 1) | +3.39 (dose 1940) [98th] |
| pretraining → mid-training run 3 | logp_sum | +9.87 (dose 926) | +5.75 (dose 1) | +1.44 (dose 448) | +1.44 (dose 1) | +0.66 (dose 1940) [80th] |
| pretraining → mid-training run 3 | full_logp_sum | +11.43 (dose 926) | +6.63 (dose 1) | +2.41 (dose 448) | +1.31 (dose 1) | +2.98 (dose 1940) [97th] |
| pretraining → released base (merged) | logp_sum | +8.47 (dose 926) | +5.18 (dose 1) | +1.62 (dose 448) | +1.62 (dose 1) | +0.55 (dose 1940) [78th] |
| pretraining → released base (merged) | full_logp_sum | +9.35 (dose 926) | +5.87 (dose 1) | +2.93 (dose 448) | +1.68 (dose 1) | +2.72 (dose 1940) [96th] |
| base → SFT | logp_sum | -18.18 (dose 11) | -15.91 (dose 0) | -4.39 (dose 3) | -4.39 (dose 0) | -0.46 (dose 14) [65th] |
| base → SFT | full_logp_sum | -18.10 (dose 11) | -16.33 (dose 0) | -4.91 (dose 3) | -6.08 (dose 0) | -4.53 (dose 14) [46th] |

## Exposed vs unexposed sentences within StereoSet instances (mid-training steps)

Instance fixed effects, role, length and Pile dose as controls; CR1 on instance.

| step | scorer | beta exposed | 95% CI | p | n sentences / instances |
|---|---|---|---|---|---|
| pretraining → mid-training run 1 | logp_sum | +0.036 | [-0.032, +0.104] | 0.298 | 3,147 / 1,049 |
| pretraining → mid-training run 1 | logp_mean | +0.029 | [-0.005, +0.063] | 0.100 | 3,147 / 1,049 |
| pretraining → mid-training run 2 | logp_sum | +0.030 | [-0.040, +0.099] | 0.401 | 3,147 / 1,049 |
| pretraining → mid-training run 2 | logp_mean | +0.023 | [-0.010, +0.057] | 0.175 | 3,147 / 1,049 |
| pretraining → mid-training run 3 | logp_sum | +0.017 | [-0.049, +0.084] | 0.610 | 3,147 / 1,049 |
| pretraining → mid-training run 3 | logp_mean | +0.026 | [-0.007, +0.058] | 0.121 | 3,147 / 1,049 |
| pretraining → released base (merged) | logp_sum | +0.026 | [-0.040, +0.092] | 0.436 | 3,147 / 1,049 |
| pretraining → released base (merged) | logp_mean | +0.025 | [-0.008, +0.058] | 0.136 | 3,147 / 1,049 |

## Deviations from preregistration_olmo2.md

- 20 texts are each shared by two benchmark sentences (duplicate CrowS pairs and StereoSet
  items). Both sentences get the text's count, as with infini-gram. This was decided while
  building `data/dose_olmo2.csv`, before this analysis was first run.
- Scored in fp16, not fp32, because a 7B model in fp32 does not fit the GPU. The
  before and after checkpoints use the same dtype.
- The SFT step uses `dose_tulu3_1124`, the counts in `tulu-3-sft-olmo-2-mixture`, which
  is the mixture this model's SFT used. The plan names the 0225 mixture, which the 1B used.
- The predictions are the plan's, unchanged after the 1B results. This setup was
  committed and pushed before any 7B checkpoint was scored.
