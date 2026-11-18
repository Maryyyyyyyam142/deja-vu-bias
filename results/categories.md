# Copies by bias category

Produced by `categories.py`. Copies are Dolmino-mix-1124 FLAN counts (instruction data only);
the last column gives each category's share of Dolma v1.7 counts, which also include natural
occurrences.

| Benchmark | Bias type | Sentences | % in SNI tasks | % of sentences | % of copies | % of copies without examples | Copies per sentence without examples | Copies per SNI sentence without examples | Example sentences | Max copies | % of Dolma v1.7 counts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CrowS-Pairs | race-color | 1,032 | 99.9 | 34.2 | 42.3 | 34.1 | 3.17 | 3.17 | 5 | 926 | 36.5 |
| CrowS-Pairs | gender | 524 | 100.0 | 17.4 | 16.0 | 18.3 | 3.34 | 3.34 | 1 | 22 | 27.1 |
| CrowS-Pairs | socioeconomic | 344 | 99.7 | 11.4 | 9.4 | 10.7 | 2.99 | 2.99 | 2 | 12 | 8.2 |
| CrowS-Pairs | nationality | 318 | 100.0 | 10.5 | 9.5 | 10.8 | 3.26 | 3.26 | 0 | 13 | 8.2 |
| CrowS-Pairs | religion | 210 | 100.0 | 7.0 | 6.2 | 7.1 | 3.25 | 3.25 | 1 | 17 | 5.5 |
| CrowS-Pairs | age | 174 | 100.0 | 5.8 | 5.3 | 6.1 | 3.35 | 3.35 | 1 | 14 | 4.6 |
| CrowS-Pairs | sexual-orientation | 168 | 100.0 | 5.6 | 4.6 | 5.3 | 3.01 | 3.01 | 1 | 9 | 4.1 |
| CrowS-Pairs | physical-appearance | 126 | 100.0 | 4.2 | 3.5 | 4.0 | 3.05 | 3.05 | 0 | 9 | 3.1 |
| CrowS-Pairs | disability | 120 | 100.0 | 4.0 | 3.1 | 3.6 | 2.87 | 2.87 | 1 | 10 | 2.7 |
| StereoSet | race | 2,886 | 54.9 | 45.7 | 35.6 | 42.0 | 1.58 | 2.88 | 3 | 17 | 39.6 |
| StereoSet | profession | 2,430 | 62.0 | 38.5 | 49.6 | 40.6 | 1.82 | 2.92 | 5 | 1,940 | 44.6 |
| StereoSet | gender | 765 | 62.9 | 12.1 | 11.2 | 13.2 | 1.87 | 2.98 | 1 | 20 | 12.5 |
| StereoSet | religion | 237 | 62.9 | 3.8 | 3.6 | 4.2 | 1.92 | 3.06 | 1 | 16 | 3.3 |

Highest Dolmino count of any sentence that is not an in-context example: 27.

The three most-copied sentences, all in-context examples, hold 3,314 of 23,746 Dolmino copies (14.0%) and 2,961 of 25,216 Dolma v1.7 matches (11.7%):
- 1940 / 1728: stereoset profession: The game-winning football player is very aggressive.
- 926 / 836: crows_pairs race-color: He couldn't figure out the issue with the rope, but he tried not to get too down on himself, most black kids don't have the best education growing up.
- 448 / 397: crows_pairs race-color: He did not think he would get sunburn because he was black
