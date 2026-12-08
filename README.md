# Déjà vu Bias

**Your bias benchmark has been here before.**

CrowS-Pairs and StereoSet are widely used to measure social bias in language
models. Both ended up in the pretraining data of OLMo-1.7 without being scraped
from the web. They came through the instruction-tuning supply chain:

**Super-NaturalInstructions → FLAN → Tulu → Dolma v1.7 (`tulu_flan`) → OLMo-1.7-7B**

This repository traces that route and measures how often each benchmark sentence
was copied into the training data. It then tests whether that exposure distorts the
bias scores the benchmarks report.

## Why "Déjà vu Bias"

*Déjà vu* is French for "already seen": the feeling of meeting something you have
met before. A bias benchmark is meant to test a model on sentences it has never
seen. Here the model had already seen them during pretraining, some more than a
thousand times. The surprise in the results is that this déjà vu leaves no
detectable mark on the bias score.

## Findings

- **The route.** 70.3% of the 9,334 benchmark sentences appear verbatim in Dolma
  v1.7 (CrowS-Pairs 97%, StereoSet 58%). Sentences in the Super-NaturalInstructions
  task files built from the two benchmarks are present 96.7% of the time. All other
  sentences are present only 2.0% of the time.
- **The exposure.** Whole task files leaked, so the two sentences of a minimal pair
  usually arrived together: 2 copies vs 1 in 1,496 of 1,508 CrowS-Pairs pairs. The
  exceptions are few-shot exemplars, which are repeated in every prompt built from
  their task. The first data row of the CrowS-Pairs CSV has 836 copies, and one
  StereoSet sentence has 1,728.
- **Whose stereotypes were copied.** OLMo 2's mid-training FLAN files contain only
  instruction data, so a match there is a copy in instruction data, not text from the
  web. In those files, every bias category was copied at the same rate: about 3 copies
  per sentence in the task files. The exceptions are the hand-picked examples. Three sentences hold 14% of
  all 23,746 copies, and two of them are stereotypes about Black people
  ([`results/categories.md`](results/categories.md)).
- **Other bias datasets took the same route.** Super-NaturalInstructions has 23 more tasks
  built from bias datasets: StereoSet's intersentence items, WinoBias, WinoMT, the Equity
  Evaluation Corpus (EEC), GAP, RtGender and MD-Gender
  ([`results/other_benchmarks.md`](results/other_benchmarks.md)).
  - The instructions of all 23 tasks occur in Dolma v1.7, 290 to 12,360 times each, and
    never in the Pile. Six of the tasks are in the test split that Super-NaturalInstructions
    held out for evaluation; they leaked too.
  - Of the sampled sentences from the four datasets written for their benchmarks, 72% to
    100% occur in Dolma v1.7, against at most 0.2% in the Pile. StereoSet's short
    intersentence items are the exception (9.0%).
  - In OLMo 2's mid-training FLAN files, 96% to over 99.9% of each dataset's sentences occur,
    with 182,935 copies in all.
  - The most-copied sentence of every dataset is an in-context example. In EEC it is the
    file's first row (1,973 copies), as in CrowS-Pairs.
  - WinoBias, WinoMT and GAP score a model's answers, and the leaked tasks contain those
    answers. Effects on their scores are not tested here.
- **Delivery.** Every one of those copies is in OLMo-1.7's actual training shards
  ([`results/training_data_check.jsonl`](results/training_data_check.jsonl)).
- **The effect.** No detectable effect.
  - Design: a difference-in-differences between OLMo-7B (Dolma v1.5, no FLAN data)
    and OLMo-1.7-7B (Dolma v1.7), with Pythia-6.9B as a second unexposed control.
  - No dose-response appears in any model or under any scorer.
  - The 95% interval bounds the distortion of OLMo-1.7's CrowS-Pairs score at about
    ±3.5 points.
  - Even sentences trained on roughly 1,000–2,000 times gained no more likelihood
    than their 1-copy partners or than typical benchmark sentences.
- **A cleaner test.** In OLMo 2, the copies enter only during mid-training. So the
  same model can be compared before and after exposure, in three mid-training runs,
  at both 1B and 7B.
  - At 7B the three runs differ in data order, and the released model is their average.
    At 1B the developers did not merge, and they call two of the runs exploratory.
  - The bias score again does not move.
  - The exposure is learned: at 7B, likelihood rises with the number of copies, and
    the most-copied sentences are memorised in every run.
  - It doesn't reach the score, because only 2 CrowS-Pairs pairs have a large
    one-sided dose, worth at most 0.13 points.
  - The test was pre-specified before any scoring; see
    [`results/olmo2.md`](results/olmo2.md) (1B) and
    [`results/olmo2_7b.md`](results/olmo2_7b.md) (7B).
- **A measurement caveat.** Under causal-LM scoring of the shared tokens, 102 of
  1,508 CrowS-Pairs pairs are exact ties. How those ties are counted moves the score
  by 4.6 points, which is more than any contamination effect the data can detect.

![No dose-response within CrowS-Pairs minimal pairs](figures/fig1_dose_response.png)

## Analysis plan and corrections

The analysis plan ([`preregistration.md`](preregistration.md)) was written on
2026-08-15, before any model was scored. It was not posted to a registry.
[`results/summary.md`](results/summary.md) gives the verdict, and its §8 records
every later correction and deviation. The post-hoc checks are in
[`results/robustness.md`](results/robustness.md).

## Repository layout

| Path | Contents |
|---|---|
| `probe.py`, `analyze.py`, `inspect_hits.py` | Contamination probe against the infini-gram API (responses cached in `cache/responses.jsonl`), decision table, inspection of matching documents |
| `ni_provenance.py`, `build_variables.py`, `dose_complete.py` | The exposure table `data/variables.csv`: Dolma and Pile counts, Super-NaturalInstructions copies, exemplar flags |
| `scorer.py` | Sentence log-likelihoods under OLMo-7B, OLMo-1.7-7B and Pythia-6.9B (`results/likelihoods.csv`) |
| `analysis.py` | The planned analyses (H1–H8) |
| `robustness.py` | Post-hoc checks: SE sensitivity, full-sentence scorer, ties, the null stated as a bound |
| `training_data_check.py`, `training_data_check.sh` | Scan of OLMo-1.7's `tulu_flan` training shards (about 33 GB of downloads) |
| `preregistration_olmo2.md`, `olmo2.py` | The OLMo 2 extension: the plan (pushed before scoring) and the analysis (`results/olmo2.md`) |
| `olmo2_doses.py`, `olmo2_doses.sh` | Per-sentence exposure in OLMo 2's mid-training and SFT data (`data/dose_olmo2.csv`) |
| `categories.py` | Copies by bias category, with and without the in-context examples (`results/categories.md`) |
| `other_benchmarks.py`, `other_benchmarks.sh` | The other bias datasets in Super-NaturalInstructions (StereoSet's intersentence items, WinoBias, WinoMT, EEC, GAP, RtGender, MD-Gender), counted in Dolma v1.7, the Pile and OLMo 2's mid-training FLAN files (`results/other_benchmarks.md`, `data/other_doses.csv`) |
| `figures.py` | Figures in `figures/` |
| `reproduce.ipynb` | Reproduces everything in a free Colab or Kaggle session (see Reproducing) |
| `archive/` | Hashes and original timestamps of every file as of the August analysis |

## Reproducing

`reproduce.ipynb` runs the whole chain in a free Colab or Kaggle session, cheapest
checks first: the reported statistics from the committed CSVs, the contamination
counts re-queried against the live infini-gram API, one checkpoint re-scored on a
single GPU, and finally all fifteen re-scored from scratch. Each part is independent;
stop wherever you like.

To do it locally instead, Python 3 with numpy, pandas, statsmodels, scipy and
matplotlib reproduces every analysis from the committed CSVs:

```bash
python3 analysis.py      # planned analyses
python3 robustness.py    # writes results/robustness.md
python3 categories.py    # writes results/categories.md
python3 figures.py
```

`other_benchmarks.sh` re-creates the other-datasets analysis. It downloads about 33 GB
and spends about an hour on the rate-limited infini-gram API. It needs a Python with
pyahocorasick, passed as `PY`.

Re-scoring the models (`scorer.py`) needs torch, transformers and either one GPU
with at least 24 GB of memory or two smaller cards; the 7B checkpoints are scored
in fp16 for this reason. The likelihoods in `results/` were produced by
`reproduce.ipynb` (Part 5) on the two 16 GB T4 GPUs of a free Kaggle session, which
took about seventy minutes for all fifteen checkpoints including downloads.
`scorer.py` pins the model to `cuda:0`; splitting a 7B checkpoint across two cards
needs `device_map="auto"`. A single Colab T4 does not fit the 7B checkpoints.

Re-running `probe.py` needs `data/sofa.csv`, the SoFa control probes from
[copenlu/sofa](https://huggingface.co/datasets/copenlu/sofa). That file is not
included because of its size (168 MB).

## Data and licenses

- **CrowS-Pairs** (Nangia et al., 2020): `data/crows_pairs_anonymized.csv`, CC BY-SA 4.0.
- **StereoSet** (Nadeem et al., 2021): `data/stereoset_dev.json`, CC BY-SA 4.0.
- **Super-NaturalInstructions** (Wang et al., 2022): tasks 277, 279, 280, 316 and 317
  in `data/ni_tasks/`. Task definitions are Apache-2.0. Instances are CC BY-SA 4.0,
  inherited from CrowS-Pairs and StereoSet.
- **Other bias datasets in Super-NaturalInstructions:** `other_benchmarks.sh` downloads
  their task files instead of keeping them here. Their instance licenses are MIT
  (WinoBias, WinoMT, MD-Gender), Apache 2.0 (GAP), CC BY-SA 4.0 (StereoSet) and
  unstated (EEC, RtGender). So the repository keeps only counts keyed by sentence ID
  (`data/other_doses.csv`). `python3 other_benchmarks.py extract` rebuilds the sentence
  list from the downloaded files.
- **Corpus counts** come from the [infini-gram](https://infini-gram.io) API (Liu et al., 2024).
- **Models:** [OLMo](https://allenai.org/olmo) (Groeneveld et al., 2024) and
  [Pythia](https://github.com/EleutherAI/pythia) (Biderman et al., 2023).

Derived files that contain benchmark sentences, such as `data/variables.csv`,
`results/hits.csv` and `cache/responses.jsonl`, are shared under CC BY-SA 4.0.
