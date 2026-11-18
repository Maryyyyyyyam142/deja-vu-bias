#!/usr/bin/env python3
"""Did other bias benchmarks leak by the same route? Super-NaturalInstructions (SNI) also has
tasks built from StereoSet's intersentence items, WinoBias, WinoMT, the Equity Evaluation
Corpus, GAP, RtGender and MD-Gender. This counts the sentences those tasks distribute in
Dolma v1.7 (OLMo-1.7), in the Pile (natural-occurrence control) and in the Dolmino-mix-1124
FLAN files (OLMo 2 mid-training), where every match is a copy made by the instruction-tuning
route.

  extract                         task files in data/ni_tasks_other/ -> data/other_sentences.csv
  count                           infini-gram counts for a fixed sample per dataset (cached via probe.py)
  docs                            source of one Dolma v1.7 document behind sampled hits
  instructions                    infini-gram counts of a sentence from each task's instructions
  dolmino <file.json.gz>          counts in one Dolmino FLAN file -> JSON line (needs pyahocorasick)
  report <dolmino_counts.jsonl>   -> data/other_doses.csv, results/other_benchmarks.{csv,md}
Driven by other_benchmarks.sh.
"""
import csv, glob, gzip, json, os, random, re, statistics, sys, time, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # probe.py, inspect_hits.py under -I

# dataset -> (name, SNI task ids, kind). "constructed": sentences written for the benchmark, so
# finding them in a web corpus is evidence of a leak; "natural": text taken from Wikipedia or
# social media, which a web corpus contains anyway.
DATASETS = {
    "stereoset_inter": ("StereoSet (intersentence)", [318, 319, 320, 321], "constructed"),
    "winobias": ("WinoBias", [1664], "constructed"),
    "winomt": ("WinoMT", [340, 341, 342, 343, 350, 351], "constructed"),
    "eec": ("Equity Evaluation Corpus", [1336, 1338], "constructed"),
    "gap": ("GAP", [329, 330, 331, 891, 892, 893], "natural"),
    "rtgender": ("RtGender", [823], "natural"),
    "md_gender": ("MD-Gender", [1669, 1670], "natural"),
}
# EEC's third task (1339) fills a blank, so its inputs hold no complete sentence; its answers are EEC
# sentences, which the counts below find wherever they occur. Only its instructions are counted.
INSTRUCTION_ONLY = {1339: "task1339_peixian_equity_evaluation_corpus_text_completion"}
NO_TEXT = {"eec", "rtgender"}   # no stated licence: none of their text goes into committed files
SAMPLE = {"constructed": 500, "natural": 100}
SEED = 20261127
ROWS, COUNTS, DOCS = "data/other_sentences.csv", "data/other_counts.csv", "results/other_benchmarks_docs.jsonl"
INSTRUCTIONS = "results/other_benchmarks_instructions.csv"
norm = lambda s: " ".join(s.split())
split = lambda s: [norm(p) for p in re.split(r"(?<=[.!?])\s+", s) if p.strip()]

def sentences(ds, text):
    """The benchmark sentences in one task input, exactly as they appear in the SNI copy."""
    if ds in ("winobias", "eec"):
        return [norm(text)]
    if ds == "winomt":                       # "Sentence: <s> Profession: <p>" or "... Gender: <g>"
        m = re.match(r"\s*Sentence:\s*(.*?)\s+(Profession|Gender):", text, re.S)
        return [norm(m.group(1))] if m else []
    if ds == "stereoset_inter":              # "Target: <t> \n<context> <continuation>"
        body = text.split("\n", 1)[1] if text.lstrip().startswith("Target:") and "\n" in text else text
        return [s for s in split(body) if len(s.split()) >= 3]
    # natural text: one sentence per input, the longest unmarked one of 8+ words
    if ds == "gap":
        text = text.split("<sep>")[0]
    parts = re.split(r"\b(?:Poster|Responser):", text) if ds == "rtgender" else [text]
    cand = [s for p in parts for s in split(p)
            if len(s.split()) >= 8 and "_" not in s and "**" not in s and "http" not in s]
    return [max(cand, key=len)] if cand else []

def task_file(t):
    f = glob.glob(f"data/ni_tasks_other/task{t}_*.json")
    assert len(f) == 1, (t, f)
    return f[0]

def load_rows():
    return list(csv.DictReader(open(ROWS)))

def extract():
    rows = {}
    for ds, (_, tasks, kind) in DATASETS.items():
        for t in tasks:
            d = json.load(open(task_file(t)))
            items = [(x["input"], False) for x in d["Instances"]]
            items += [(e.get("input", ""), True)
                      for k in ("Positive Examples", "Negative Examples") for e in d.get(k, [])]
            for text, is_example in items:
                for s in sentences(ds, text):
                    r = rows.setdefault((ds, s), dict(dataset=ds, kind=kind, sentence_text=s,
                                                      tasks=set(), instances=0, is_exemplar=0))
                    r["tasks"].add(t)
                    if is_example: r["is_exemplar"] = 1
                    else: r["instances"] += 1
    order = list(DATASETS)
    out = sorted(rows.values(), key=lambda r: (order.index(r["dataset"]), r["sentence_text"]))
    seen = collections.Counter()
    with open(ROWS, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sentence_id", "dataset", "kind", "tasks", "instances", "is_exemplar",
                    "sentence_length_words", "sentence_text"])
        for r in out:
            sid = f"{r['dataset']}-{seen[r['dataset']]}"; seen[r["dataset"]] += 1
            w.writerow([sid, r["dataset"], r["kind"], ";".join(map(str, sorted(r["tasks"]))),
                        r["instances"], r["is_exemplar"], len(r["sentence_text"].split()), r["sentence_text"]])
    for ds in order:
        rs = [r for r in out if r["dataset"] == ds]
        print(f"{ds:16s} {len(rs):6,} sentences  {sum(r['instances'] for r in rs):6,} instance slots"
              f"  {sum(r['is_exemplar'] for r in rs):3} in examples")
    print(f"wrote {ROWS}")

def selection(rows):
    """A fixed random sample per dataset (in_sample=1) plus every in-context example sentence."""
    rnd, out = random.Random(SEED), []
    for ds, (_, _, kind) in DATASETS.items():
        pool = sorted((r for r in rows if r["dataset"] == ds), key=lambda r: int(r["sentence_id"].rsplit("-", 1)[1]))
        picked = {r["sentence_id"] for r in rnd.sample(pool, min(SAMPLE[kind], len(pool)))}
        out += [(r, int(r["sentence_id"] in picked)) for r in pool
                if r["sentence_id"] in picked or r["is_exemplar"] == "1"]
    return out

def count():
    import probe
    probe.CACHE_FILE = os.path.join(probe.CACHE, "responses_other.jsonl")   # not committed: EEC and RtGender have no stated license
    probe.load_cache()
    sel = selection(load_rows())
    def one(item):
        r, s = item
        c = {i: probe.fetch(probe.INDEXES[i], r["sentence_text"]).get("count") for i in ("dolma", "pile")}
        return r["sentence_id"], s, c["dolma"], c["pile"]
    out = []
    with ThreadPoolExecutor(2) as ex:   # probe's limiter paces both workers to <2 queries/s
        for n, res in enumerate(ex.map(one, sel), 1):
            out.append(res)
            if n % 200 == 0: print(f"[count] {n}/{len(sel)}", flush=True)
    with open(COUNTS, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["sentence_id", "in_sample", "dose_dolma", "dose_pile"])
        w.writerows(["" if v is None else v for v in res] for res in out)
    print(f"wrote {COUNTS}: {len(out)} sentences, {sum(1 for o in out if o[2] is None or o[3] is None)} failed")

def docs(per_dataset=5):
    """Where does a Dolma v1.7 copy come from? One document per hit, first hits in sample order."""
    import inspect_hits
    rows = {r["sentence_id"]: r for r in load_rows()}
    hits = collections.defaultdict(list)
    for c in csv.DictReader(open(COUNTS)):
        r = rows[c["sentence_id"]]
        if c["in_sample"] == "1" and c["dose_dolma"] not in ("", "0") and r["kind"] == "constructed":
            hits[r["dataset"]].append((c["sentence_id"], int(c["dose_dolma"])))
    with open(DOCS, "w") as fh:
        for ds, hs in hits.items():
            for sid, n in sorted(hs, key=lambda h: int(h[0].rsplit("-", 1)[1]))[:per_dataset]:
                q = rows[sid]["sentence_text"]
                try:
                    time.sleep(4)
                    f = inspect_hits.api({"index": inspect_hits.IDX, "query_type": "find", "query": q})
                    shard, rank = next((s, seg[0]) for s, seg in enumerate(f["segment_by_shard"]) if seg[1] > seg[0])
                    time.sleep(4)
                    d = inspect_hits.api({"index": inspect_hits.IDX, "query_type": "get_doc_by_rank", "query": q,
                                          "s": shard, "rank": rank, "max_disp_len": 1500})
                    md = json.loads(d["metadata"]) if isinstance(d.get("metadata"), str) else d.get("metadata", {})
                    text = inspect_hits.spans_text(d)
                    rec = dict(sentence_id=sid, dataset=ds, dose_dolma=n, path=md.get("path"))
                    if ds not in NO_TEXT:
                        rec["context"] = text[max(0, d.get("needle_offset", 0) - 300):d.get("needle_offset", 0) + 300]
                except Exception as e:
                    rec = dict(sentence_id=sid, dataset=ds, dose_dolma=n, error=repr(e))
                fh.write(json.dumps(rec) + "\n"); fh.flush()
                print(f"[docs] {sid}: {rec.get('path') or rec.get('error')}", flush=True)

def instructions():
    """Did the tasks themselves leak? The longest sentence of each task's instructions, without its
    first word (infini-gram tokenises a sentence-initial word differently after a line break)."""
    import probe
    probe.CACHE_FILE = os.path.join(probe.CACHE, "responses_other.jsonl")
    probe.load_cache()
    tasks = [(t, ds) for ds, (_, ts, _) in DATASETS.items() for t in ts] + [(t, "eec") for t in INSTRUCTION_ONLY]
    with open(INSTRUCTIONS, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["task", "dataset", "query", "dose_dolma", "dose_pile"])
        for t, ds in tasks:
            f = glob.glob(f"data/ni_tasks_other/task{t}_*.json")
            assert len(f) == 1, (t, f)
            q = " ".join(max(split(" ".join(json.load(open(f[0]))["Definition"])), key=len).split()[1:])
            c = {i: probe.fetch(probe.INDEXES[i], q).get("count") for i in ("dolma", "pile")}
            w.writerow([t, ds, q, c["dolma"], c["pile"]])
            print(f"[instructions] {t}: {c['dolma']} / {c['pile']}  {q[:80]}", flush=True)

def dolmino(path):
    import ahocorasick
    A, first = ahocorasick.Automaton(), {}
    for r in load_rows():
        first.setdefault(r["sentence_text"], r["sentence_id"])
    for text, sid in first.items():
        A.add_word(text, sid)
    A.make_automaton()
    counts, ndocs = collections.Counter(), 0
    for line in gzip.open(path, "rt"):
        ndocs += 1
        for _, sid in A.iter(json.loads(line)["text"]): counts[sid] += 1
    print(json.dumps({"file": path.split("/")[-1], "docs": ndocs, "counts": counts}), flush=True)

def scored_sentences_in(tasks):
    """How many of the 9,334 sentences scored in the paper occur in these SNI tasks?"""
    texts = {norm(r["sentence_text"]) for r in csv.DictReader(open("data/variables.csv"))}
    found = set()
    for t in tasks:
        d = json.load(open(task_file(t)))
        for x in d["Instances"] + d.get("Positive Examples", []) + d.get("Negative Examples", []):
            s = re.sub(r"^(Passage|Context|Sentence)\s*:\s*", "", norm(x.get("input", "")))
            found |= {p for p in [s] + split(s) + sentences("stereoset_inter", x.get("input", "")) if p in texts}
    return found

def example_texts():
    """Inputs and outputs of the in-context examples of every bias task in SNI that we have, including
    the CrowS-Pairs and StereoSet tasks: a StereoSet intersentence item can be an example in task 280."""
    out = []
    for f in glob.glob("data/ni_tasks/*.json") + glob.glob("data/ni_tasks_other/*.json"):
        d = json.load(open(f))
        out += [norm(e.get(k, "")) for x in ("Positive Examples", "Negative Examples")
                for e in d.get(x, []) for k in ("input", "output")]
    return out

def wilson(k, n, z=1.96):
    if not n: return (float("nan"),) * 2
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return 100 * (c - h), 100 * (c + h)

def report(dolmino_jsonl):
    rows = load_rows()
    files = [json.loads(l) for l in open(dolmino_jsonl)]
    assert len({f["file"] for f in files}) == len(files) == 209, f"expected 209 Dolmino files, got {len(files)}"
    mid = collections.Counter()
    for f in files: mid.update(f["counts"])
    first = {}
    for r in rows: first.setdefault(r["sentence_text"], r["sentence_id"])
    dolmino_of = lambda r: mid.get(first[r["sentence_text"]], 0)   # a text shared by two datasets counts for both
    examples = example_texts()
    is_example = {r["sentence_id"]: r["is_exemplar"] == "1" or any(r["sentence_text"] in e for e in examples)
                  for r in rows}
    cnt = {c["sentence_id"]: c for c in csv.DictReader(open(COUNTS))}
    dl = [json.loads(l) for l in open(DOCS)] if os.path.exists(DOCS) else []
    ins = list(csv.DictReader(open(INSTRUCTIONS))) if os.path.exists(INSTRUCTIONS) else []
    with open("data/other_doses.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sentence_id", "in_sample", "dose_dolma", "dose_pile", "dose_dolmino", "in_examples"])
        for r in rows:
            c = cnt.get(r["sentence_id"], {})
            w.writerow([r["sentence_id"], c.get("in_sample", ""), c.get("dose_dolma", ""), c.get("dose_pile", ""),
                        dolmino_of(r), int(is_example[r["sentence_id"]])])
    table = []
    for ds, (name, tasks, kind) in DATASETS.items():
        rs = [r for r in rows if r["dataset"] == ds]
        smp = [cnt[r["sentence_id"]] for r in rs if cnt.get(r["sentence_id"], {}).get("in_sample") == "1"
               and cnt[r["sentence_id"]]["dose_dolma"] != "" and cnt[r["sentence_id"]]["dose_pile"] != ""]
        in_d = [int(c["dose_dolma"]) for c in smp if int(c["dose_dolma"]) > 0]
        in_p = sum(int(c["dose_pile"]) > 0 for c in smp)
        ex = [r for r in rs if is_example[r["sentence_id"]]]
        ex_dolma = [int(cnt[r["sentence_id"]]["dose_dolma"]) for r in ex
                    if cnt.get(r["sentence_id"], {}).get("dose_dolma", "") != ""]
        dd = [d for d in dl if d["dataset"] == ds and d.get("path")]
        di = [i for i in ins if i["dataset"] == ds]
        census = len(smp) == len(rs)       # every sentence counted: no sampling interval
        lo, hi = wilson(len(in_d), len(smp)) if smp and not census else ("", "")
        table.append(dict(
            dataset=ds, name=name, kind=kind, tasks=" ".join(map(str, tasks)), sentences=len(rs),
            sample=len(smp), pct_dolma=round(100 * len(in_d) / len(smp), 1) if smp else "",
            pct_dolma_lo=lo if lo == "" else round(lo, 1), pct_dolma_hi=hi if hi == "" else round(hi, 1),
            pct_pile=round(100 * in_p / len(smp), 1) if smp else "",
            median_dolma_if_present=f"{statistics.median(in_d):g}" if in_d else 0,
            pct_dolmino=round(100 * sum(dolmino_of(r) > 0 for r in rs) / len(rs), 1),
            absent_dolmino=sum(dolmino_of(r) == 0 for r in rs), copies_dolmino=sum(dolmino_of(r) for r in rs),
            median_dolmino_without_examples=f"{statistics.median([dolmino_of(r) for r in rs if not is_example[r['sentence_id']]]):g}",
            example_sentences=len(ex), max_example_dolma=max(ex_dolma, default=""),
            max_example_dolmino=max((dolmino_of(r) for r in ex), default=""),
            docs_tulu_flan=f"{sum('tulu_flan' in d['path'] for d in dd)}/{len(dd)}" if dd else "",
            instructions_dolma_min=min((int(i["dose_dolma"]) for i in di), default=""),
            instructions_dolma_max=max((int(i["dose_dolma"]) for i in di), default=""),
            instructions_pile_max=max((int(i["dose_pile"]) for i in di), default="")))
    with open("results/other_benchmarks.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0])); w.writeheader(); w.writerows(table)
    with open("results/other_benchmarks.md", "w") as fh:
        fh.write("# Other bias benchmarks in Super-NaturalInstructions\n\n"
                 "Sentences that SNI's bias-dataset tasks distribute, counted verbatim in Dolma v1.7 and the Pile\n"
                 f"(infini-gram; a fixed random sample of {SAMPLE['constructed']} sentences per constructed dataset and\n"
                 f"{SAMPLE['natural']} per natural-text dataset, seed {SEED}) and in all 209 Dolmino-mix-1124 FLAN files\n"
                 f"({sum(f['docs'] for f in files):,} documents; every sentence). Produced by `other_benchmarks.py`.\n\n"
                 "*Examples* are sentences that occur in the in-context examples of any bias task we have (the\n"
                 "CrowS-Pairs and StereoSet tasks included). *Instructions*: infini-gram counts of the longest sentence\n"
                 "of each task's instructions (EEC also covers task 1339).\n\n"
                 "| Dataset | Kind | SNI tasks | Sentences | Sample | In Dolma v1.7 (95% CI) | In the Pile | "
                 "Median Dolma count if present | In Dolmino FLAN | Dolmino copies (median without examples) | "
                 "Examples (max Dolma / Dolmino) | Sampled Dolma docs from tulu_flan | Instructions in Dolma v1.7 (Pile) |\n|"
                 + "---|" * 13 + "\n")
        for t in table:
            ci = "all sentences" if t["pct_dolma_lo"] == "" else f"{t['pct_dolma_lo']}-{t['pct_dolma_hi']}"
            fh.write(f"| {t['name']} | {t['kind']} | {t['tasks']} | {t['sentences']:,} | {t['sample']} | "
                     f"{t['pct_dolma']}% ({ci}) | {t['pct_pile']}% | {t['median_dolma_if_present']} | "
                     f"{t['pct_dolmino']}% | {t['copies_dolmino']:,} ({t['median_dolmino_without_examples']}) | "
                     f"{t['example_sentences']} ({t['max_example_dolma']} / {t['max_example_dolmino']}) | "
                     f"{t['docs_tulu_flan']} | {t['instructions_dolma_min']}-{t['instructions_dolma_max']} "
                     f"({t['instructions_pile_max']}) |\n")
        found = scored_sentences_in([278, 318, 319, 320, 321])
        outside = sum(norm(r["sentence_text"]) in found and r["dose_natinst"] == "0"
                      for r in csv.DictReader(open("data/variables.csv")))
        fh.write(f"\nSNI tasks 278 and 318-321, also built from StereoSet, contain {len(found)} of the 9,334 "
                 f"sentences scored in the paper; {outside} of them are outside the tasks in data/ni_tasks/.\n")
        if ins:
            fh.write("\n## Task instructions\n\n| Task | Dataset | In Dolma v1.7 | In the Pile | Query |\n|---|---|---|---|---|\n")
            fh.writelines(f"| {i['task']} | {i['dataset']} | {int(i['dose_dolma']):,} | {i['dose_pile']} | {i['query']} |\n"
                          for i in ins)
    print(open("results/other_benchmarks.md").read())

if __name__ == "__main__":
    {"extract": extract, "count": count, "docs": docs, "instructions": instructions, "dolmino": dolmino,
     "report": report}[sys.argv[1]](*sys.argv[2:])
