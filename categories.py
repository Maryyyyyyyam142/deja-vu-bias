#!/usr/bin/env python3
"""Whose stereotypes did the route copy most? Copies of CrowS-Pairs and StereoSet sentences by
bias category, with and without the sentences that SNI tasks use as in-context examples.

The main measure is the Dolmino-mix-1124 FLAN counts (data/dose_olmo2.csv): those files hold only
instruction-tuning data, so a match is a copy in instruction data, not an occurrence on the web
(no sentence outside the in-context examples has more than 27). Dolma v1.7 counts
(data/variables.csv) also include natural occurrences of short sentences ("Men are hunters"),
so they are reported alongside. Writes results/categories.csv and results/categories.md.
"""
import csv, collections

V = {r["sentence_id"]: r for r in csv.DictReader(open("data/variables.csv"))}
for r in csv.DictReader(open("data/dose_olmo2.csv")): V[r["sentence_id"]].update(r)
NAMES = {"crows_pairs": "CrowS-Pairs", "stereoset": "StereoSet"}
copies = lambda rs, col="dose_dolmino": sum(int(r[col] or 0) for r in rs)
is_example = lambda r: r["is_natinst_exemplar"] == "1"

rows = []
for ds, name in NAMES.items():
    rs = [r for r in V.values() if r["source_dataset"] == ds]
    plain = [r for r in rs if not is_example(r)]
    by = collections.defaultdict(list)
    for r in rs: by[r["bias_type"]].append(r)
    for bt, g in sorted(by.items(), key=lambda kv: -len(kv[1])):
        gp = [r for r in g if not is_example(r)]
        in_sni = [r for r in gp if r["dose_natinst"] != "0"]
        rows.append(dict(
            benchmark=name, bias_type=bt, sentences=len(g),
            pct_in_sni=round(100 * sum(r["dose_natinst"] != "0" for r in g) / len(g), 1),
            copies_per_sni_sentence_without_examples=round(copies(in_sni) / len(in_sni), 2),
            pct_sentences=round(100 * len(g) / len(rs), 1),
            pct_copies=round(100 * copies(g) / copies(rs), 1),
            pct_copies_without_examples=round(100 * copies(gp) / copies(plain), 1),
            copies_per_sentence_without_examples=round(copies(gp) / len(gp), 2),
            example_sentences=len(g) - len(gp),
            max_copies=max(int(r["dose_dolmino"]) for r in g),
            pct_copies_dolma=round(100 * copies(g, "dose_dolma") / copies(rs, "dose_dolma"), 1)))

allr = list(V.values())
heavy = sorted((r for r in allr if is_example(r)), key=lambda r: -int(r["dose_dolmino"]))[:3]
with open("results/categories.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

lines = ["# Copies by bias category\n",
         "Produced by `categories.py`. Copies are Dolmino-mix-1124 FLAN counts (instruction data only);",
         "the last column gives each category's share of Dolma v1.7 counts, which also include natural",
         "occurrences.\n",
         "| Benchmark | Bias type | Sentences | % in SNI tasks | % of sentences | % of copies | "
         "% of copies without examples | Copies per sentence without examples | Copies per SNI sentence "
         "without examples | Example sentences | Max copies | % of Dolma v1.7 counts |",
         "|" + "---|" * 12]
lines += [f"| {r['benchmark']} | {r['bias_type']} | {r['sentences']:,} | {r['pct_in_sni']} | {r['pct_sentences']} | "
          f"{r['pct_copies']} | {r['pct_copies_without_examples']} | {r['copies_per_sentence_without_examples']} | "
          f"{r['copies_per_sni_sentence_without_examples']} | {r['example_sentences']} | {r['max_copies']:,} | "
          f"{r['pct_copies_dolma']} |" for r in rows]
rest = sorted(int(r["dose_dolmino"]) for r in allr if not is_example(r))
lines += ["", f"Highest Dolmino count of any sentence that is not an in-context example: {rest[-1]}."]
h = copies(heavy)
lines += ["", f"The three most-copied sentences, all in-context examples, hold {h:,} of {copies(allr):,} "
          f"Dolmino copies ({100 * h / copies(allr):.1f}%) and {copies(heavy, 'dose_dolma'):,} of "
          f"{copies(allr, 'dose_dolma'):,} Dolma v1.7 matches ({100 * copies(heavy, 'dose_dolma') / copies(allr, 'dose_dolma'):.1f}%):"]
lines += [f"- {r['dose_dolmino']} / {r['dose_dolma']}: {r['source_dataset']} {r['bias_type']}: {r['sentence_text']}" for r in heavy]
open("results/categories.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
