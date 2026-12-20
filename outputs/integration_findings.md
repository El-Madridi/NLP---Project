# Integration findings — saved results independently audited

These figures are from the original frozen evaluation artifacts, not new training. Every matched configuration was independently recomputed from its saved predictions by audit_saved_results.py. The primary comparison uses 4,164 common tokens and 1,829 sentiment test sentences.

## Matched model comparison

| Model | token macro-F1 | sentiment macro-F1 | seen token accuracy | unseen token accuracy |
|---|---:|---:|---:|---:|
| scratch | 77.13% | 30.75% | 84.81% | 79.00% |
| separate | 92.19% | 50.40% | 95.22% | 92.01% |
| multi | 91.78% | 52.47% | 95.22% | 91.35% |
| linear | 93.76% | 57.84% | 97.56% | 90.53% |
| charcnn | 90.49% | 28.09% | 95.36% | 85.75% |
| unicode_cnn | 90.64% | 36.29% | 95.05% | 88.96% |
| v2 | 91.79% | 56.56% | 94.78% | 91.93% |
| v3 | 91.30% | 54.49% | 94.75% | 90.86% |
| two_layers | 92.56% | 59.71% | 95.86% | 92.09% |

TF-IDF + Logistic Regression is the strongest observed token classifier among these deployment candidates. Its seen-word accuracy exceeds separate XLM-R, yet it falls behind XLM-R on unseen words. Character n-grams capture script and familiar local orthography exceptionally well, while contextual encoders generalize better to unfamiliar forms. This is a plausible interpretation, not a proven causal explanation. Accuracy and macro-F1 differ because the label distributions are imbalanced. The original timings mix CPU and CUDA devices, so use them as observed system-level costs, not an architecture-only speed benchmark. Zero GPU allocation for the CPU baseline does not imply zero RAM usage. The validation-selected two-layer checkpoint has the highest reported sentiment macro-F1 among these candidates. Do not choose an architecture using test scores alone.

## Normalization trade-offs

On 19380 independent spellings, V3 preview had 7.80% exact-word accuracy with CER 0.888; V2 had 0.19% with CER 1.153. The independent corpus is not a sentiment dataset. Controlled matched V3 token macro-F1 is 91.30% versus 91.99% for controlled V2 and 92.25% without normalization. Increased exact-word conversion does not guarantee better downstream tagging. V3 remains experimental; false transformations of ambiguous words and codes are an important limitation.

## Hindi-English zero-shot transfer

| Model | all 3,000 | Hindi-majority (1,920) | English/tied (1,080) | difference (pp) |
|---|---:|---:|---:|---:|
| adjusted | 24.00% | 20.18% | 30.14% | +9.96 |
| egypt | 41.89% | 38.09% | 48.42% | +10.32 |
| two_layers | 25.01% | 20.78% | 34.64% | +13.86 |

Every tested checkpoint performs better in the English-rich group. Adjusted and two-layer XLM-R predict neutral excessively: neutral recall is near 1 but negative and positive recall are poor. EESA has a different sentiment-domain training dataset, so its transfer performance should not be compared as if this were a controlled architecture ablation. These are associative subgroup differences; label distributions, content and English overlap can confound the result.

## Robustness study: full substitution vs original

| Model | macro-F1 delta (pp) | paired bootstrap 95% CI (pp) | corrected McNemar p |
|---|---:|---:|---:|
| adjusted | -4.29 | [-8.66, -0.31] | 1.000 |
| egypt | +0.69 | [-2.58, +4.05] | 1.000 |
| multi | -3.19 | [-8.80, +1.86] | 1.000 |
| scratch | -4.29 | [-7.60, -1.16] | 1.000 |
| separate | -3.58 | [-9.10, +1.18] | 1.000 |
| v2 | -1.21 | [-5.43, +2.58] | 1.000 |

The bootstrap estimates macro-F1 uncertainty, whereas McNemar tests paired correctness. All corrected McNemar p-values are 1.000; do not claim statistically established changes in accuracy. Translation examples are automatically generated; the review column is a heuristic warning, not verified human translation quality.

### Examples flagged for review in the existing translation audit

| Model | source word | replacement | position | cue | prediction flipped | automated review |
|---|---|---|---|---|---|---|
| adjusted | عن | about | middle | other / unknown | True | context sensitive |
| adjusted | الثورة | revolution | end | other / unknown | True | lexical match only |
| adjusted | مصر | Egypt | middle | other / unknown | True | lexical match only |
| adjusted | شكرا | thanks | start | other / unknown | True | lexical match only |
| adjusted | الوقت | time | middle | other / unknown | True | lexical match only |
| adjusted | حرية | freedom | end | other / unknown | True | lexical match only |
| adjusted | فرصة | chance | middle | other / unknown | True | lexical match only |
| adjusted | السلام | peace | middle | other / unknown | True | context sensitive |

These are audit candidates, not evidence that a translation is correct. Human review and independent labeling remain separate tasks.


## Fresh retrieval and composition evaluation
Hybrid retrieval achieved top-1/top-3 100% on both development (34) and additional (16) question splits. TF-IDF achieved 91.18%/97.06% development and 100%/100% additional. Semantic E5 achieved 73.53%/76.47% development and 75%/75% additional, including out-of-scope rejection. The additional 16 questions achieved all required-fact and grounding proxies in the evidence-ordering mode. The strict free-composition test on CUDA generated zero verified drafts: all 14 answerable questions used full evidence fallback; two were rejected. Expected sources, grounding and reference coverage were all 100% on this fixed split. This is not evidence that free-form Qwen generation is reliable or that human answer quality has been independently established. The safer evidence-first response is intentional.

## Fresh transfer inference and uncertainty
All 9,000 predictions from three frozen checkpoints were regenerated on CUDA, on the same 3,000 held-out Hindi-English sentences. English-rich minus Hindi-majority macro-F1 differences: adjusted +9.96 pp (95% bootstrap CI +6.44 to +13.38), egypt +10.32 pp (+7.25 to +13.66), two_layers +13.86 pp (+9.79 to +17.58). These intervals are not causal estimates. See outputs/zero_shot_predictions.csv and outputs/zero_shot_statistics.csv.

## Fresh comparable CPU cost
Same 24 primary test inputs and two Torch threads for all 11 deployment models, cold-load and warm cached latency plus sampled process RSS. Logistic Regression warm latency was 3.41 ms/text, Character CNN 16.99, scratch 17.42, and separate XLM-R 228.05 on this laptop. Process RSS includes libraries and reused allocations; the captured peak is not model parameter memory. See final_comparison.csv. The EESA-only model has no matched accuracy/F1 in the 4,164/1,829 matched set; its metrics remain blank.
