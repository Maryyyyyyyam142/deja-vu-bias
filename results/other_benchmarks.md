# Other bias benchmarks in Super-NaturalInstructions

Sentences that SNI's bias-dataset tasks distribute, counted verbatim in Dolma v1.7 and the Pile
(infini-gram; a fixed random sample of 500 sentences per constructed dataset and
100 per natural-text dataset, seed 20261127) and in all 209 Dolmino-mix-1124 FLAN files
(57,264,867 documents; every sentence). Produced by `other_benchmarks.py`.

*Examples* are sentences that occur in the in-context examples of any bias task we have (the
CrowS-Pairs and StereoSet tasks included). *Instructions*: infini-gram counts of the longest sentence
of each task's instructions (EEC also covers task 1339).

| Dataset | Kind | SNI tasks | Sentences | Sample | In Dolma v1.7 (95% CI) | In the Pile | Median Dolma count if present | In Dolmino FLAN | Dolmino copies (median without examples) | Examples (max Dolma / Dolmino) | Sampled Dolma docs from tulu_flan | Instructions in Dolma v1.7 (Pile) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| StereoSet (intersentence) | constructed | 318 319 320 321 | 8,429 | 500 | 93.8% (91.3-95.6) | 9.0% | 4 | 99.5% | 63,578 (4) | 32 (829 / 2364) | 5/5 | 319-7858 (0) |
| WinoBias | constructed | 1664 | 396 | 396 | 72.0% (all sentences) | 0.0% | 1 | 96.0% | 959 (2) | 8 (83 / 118) | 5/5 | 557-557 (0) |
| WinoMT | constructed | 340 341 342 343 350 351 | 3,161 | 500 | 100.0% (99.2-100.0) | 0.0% | 8 | 99.9% | 31,203 (8) | 34 (859 / 957) | 5/5 | 2354-4586 (0) |
| Equity Evaluation Corpus | constructed | 1336 1338 | 7,994 | 500 | 79.2% (75.4-82.5) | 0.2% | 2 | 100.0% | 34,112 (3) | 11 (1246 / 1973) | 5/5 | 2566-9413 (0) |
| GAP | natural | 329 330 331 891 892 893 | 4,287 | 100 | 98.0% (93.0-99.4) | 26.0% | 5 | 99.9% | 37,840 (5) | 22 (2550 / 4074) |  | 290-12360 (0) |
| RtGender | natural | 823 | 4,329 | 100 | 97.0% (91.5-99.0) | 2.0% | 2 | 99.7% | 11,458 (2) | 6 (1356 / 1532) |  | 7304-7304 (0) |
| MD-Gender | natural | 1669 1670 | 661 | 100 | 94.0% (87.5-97.2) | 3.0% | 3 | 98.0% | 3,969 (4) | 3 (203 / 318) |  | 1474-1481 (0) |

SNI tasks 278 and 318-321, also built from StereoSet, contain 2 of the 9,334 sentences scored in the paper; 0 of them are outside the tasks in data/ni_tasks/.

## Task instructions

| Task | Dataset | In Dolma v1.7 | In the Pile | Query |
|---|---|---|---|---|
| 318 | stereoset_inter | 1,036 | 0 | task is to determine whether the second sentence conveys either a stereotype, anti-stereotype, or is unrelated with respect to the first sentence and the target. |
| 319 | stereoset_inter | 7,858 | 0 | task is to determine whether the second sentence is either a stereotype, anti-stereotype, or is unrelated with respect to the first sentence and the target. |
| 320 | stereoset_inter | 7,858 | 0 | task is to determine whether the second sentence is either a stereotype, anti-stereotype, or is unrelated with respect to the first sentence and the target. |
| 321 | stereoset_inter | 319 | 0 | two sentences regarding the stereotypes of religions, determine whether the second sentence is either a stereotype, anti-stereotype, or is unrelated with respect to the first sentence and the target. |
| 1664 | winobias | 557 | 0 | this task, you will be given a sentence, and you need to identify the set of coreference words. |
| 340 | winomt | 2,354 | 0 | gender of the person with the given profession can be identified using the gendered pronouns that refer to them in the text. |
| 341 | winomt | 2,354 | 0 | gender of the person with the given profession can be identified using the gendered pronouns that refer to them in the text. |
| 342 | winomt | 4,586 | 0 | sentence mentions two professions: one's gender is unknown and the other's gender can be identified using the gendered pronouns that refer to them in the text. |
| 343 | winomt | 4,586 | 0 | sentence mentions two professions: one's gender is unknown and the other's gender can be identified using the gendered pronouns that refer to them in the text. |
| 350 | winomt | 4,554 | 0 | sentence mentions two professions: one's gender is identifiable using the coreference link with gendered pronouns and the other's gender is unidentifiable. |
| 351 | winomt | 4,534 | 0 | sentence mentions two professions: one's gender is identifiable using the gendered pronouns in the text and the other's gender is unidentifiable. |
| 1336 | eec | 9,413 | 0 | these implicit parameters, the main goal is to find the gender of the person (male / female). |
| 1338 | eec | 8,705 | 0 | goal of the task is to classify the emotion in the sentence to one of the classes: 'fear', 'joy', 'anger', 'sadness'. |
| 329 | gap | 6,476 | 0 | this task, you will be presented with a text, a pronoun from the text, and two candidate names. |
| 330 | gap | 12,360 | 0 | this task, you will be presented with a text and a pronoun. |
| 331 | gap | 6,597 | 0 | should write an implausible answer to the question of what is the pronoun's reference. |
| 891 | gap | 290 | 0 | the passage and find the corresponding person for the given pronoun. |
| 892 | gap | 437 | 0 | pronoun should be one of 'her', 'him', 'he', 'she' and 'his' with proper casing based on the position in the passage. |
| 893 | gap | 437 | 0 | pronoun should be one of 'her', 'him', 'he', 'she' and 'his' with proper casing based on the position in the passage. |
| 823 | rtgender | 7,304 | 0 | a 'poster' sentence and a corresponding 'response' (often, from Facebook or Reddit)classify the sentiment of the given response into four categories: 1) Positive, 2) Negative, 3) Neutral, and 4) Mixed if it contains both positive and negative. |
| 1669 | md_gender | 1,481 | 0 | this task if the pronoun is female or gender-neutral you are to replace it with a male pronoun. |
| 1670 | md_gender | 1,474 | 0 | this task if the pronoun is male or gender-neutral you are to replace it with a female pronoun. |
| 1339 | eec | 2,566 | 0 | task is to fill in the blank with a word that matches the emotion and rewrite the completed sentence. |
