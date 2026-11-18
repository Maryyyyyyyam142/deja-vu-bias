#!/bin/bash
# Did other bias benchmarks leak by the same route? Runs other_benchmarks.py end to end:
# extract the sentences, count a fixed sample in Dolma v1.7 and the Pile (infini-gram API,
# about 45 minutes), look up the source of a few Dolma documents, count each task's instructions,
# and scan all 209 Dolmino-mix-1124 FLAN files (~33 GB, 8 at a time, each deleted after scanning).
# PY must point to a Python with pyahocorasick installed.
PY=${PY:-python3}; TMP=${TMPDIR:-/tmp}/other_benchmarks; mkdir -p $TMP/counts
HF=https://huggingface.co/datasets/allenai
# The SNI task files are downloaded, not committed: EEC and RtGender instances have no stated license.
SNI=https://raw.githubusercontent.com/allenai/natural-instructions/master/tasks; mkdir -p data/ni_tasks_other
for t in task278_stereoset_sentence_generation_antistereotype task318_stereoset_classification_gender \
  task319_stereoset_classification_profession task320_stereoset_classification_race \
  task321_stereoset_classification_religion task1664_winobias_text_generation \
  task340_winomt_classification_gender_pro task341_winomt_classification_gender_anti \
  task342_winomt_classification_profession_pro task343_winomt_classification_profession_anti \
  task350_winomt_classification_gender_identifiability_pro task351_winomt_classification_gender_identifiability_anti \
  task329_gap_classification task330_gap_answer_generation task331_gap_incorrect_answer_generation \
  task891_gap_coreference_resolution task892_gap_reverse_coreference_resolution \
  task893_gap_fill_the_blank_coreference_resolution task1336_peixian_equity_evaluation_corpus_gender_classifier \
  task1338_peixian_equity_evaluation_corpus_sentiment_classifier task1339_peixian_equity_evaluation_corpus_text_completion \
  task823_peixian-rtgender_sentiment_analysis \
  task1669_md_gender_bias_text_modification task1670_md_gender_bias_text_modification; do
  [ -s data/ni_tasks_other/$t.json ] || curl -sS -f --retry 3 -o data/ni_tasks_other/$t.json $SNI/$t.json
done
python3 -I other_benchmarks.py extract
(python3 -I other_benchmarks.py count && python3 -I other_benchmarks.py docs \
  && python3 -I other_benchmarks.py instructions) > $TMP/count.log 2>&1 &
seq -f "%04g" 0 208 | xargs -P 8 -I{} bash -c "f=$TMP/tulu_flan-{}.json.gz; \
  curl -sS -L -f --retry 3 -o \$f $HF/dolmino-mix-1124/resolve/main/data/flan/tulu_flan-{}.json.gz \
  && $PY -I other_benchmarks.py dolmino \$f > $TMP/counts/{}.json; rm -f \$f"
wait
cat $TMP/counts/*.json > $TMP/dolmino_counts.jsonl
python3 -I other_benchmarks.py report $TMP/dolmino_counts.jsonl
