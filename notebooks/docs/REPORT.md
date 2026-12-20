# Arabic, English and Franco in social-media text

## 1. Introduction
This project predicts a language tag per token and a sentiment label per sentence. It tests whether sharing an encoder helps both tasks. The evaluation distinguishes training from scratch, task-specific fine-tuning and joint learning.

## 2. Dataset
[Sabty et al.](https://github.com/CSabty/Arabic-English-Intra-Word-Code-Switching-Corpus) provide 2,507 code-switched sequences with 30,321 original tokens. We used their supplied segmentation for 777 mixed words and mapped named entities, ambiguous cases and third languages to OTHER. This measures tagging with known boundaries. The interactive tokenizer lacks those human boundaries.

[ASTD](https://github.com/mahmoudnabil/ASTD) contains 10,006 tweets. We used its official unbalanced split indices. POS and NEG denote positive and negative sentiment. OBJ serves as a proxy for neutral. We excluded 832 rows marked NEUTRAL because the repository describes a mixed category. This is a modified task. Objective reporting and neutral sentiment are distinct concepts. The sentiment data alone cannot establish performance on mixed-script text.

| Split | Language sequences | Sentiment tweets |
|---|---:|---:|
| Train | 1716 | 5503 |
| Validation | 370 | 1831 |
| Test | 355 | 1829 |

## 3. Preprocessing
The pipeline normalizes Unicode and case for duplicate checks. It removed 65 duplicates and excluded 12 conflicting or overlapping records. Language samples use a deterministic split with seed 42. The scratch vocabulary uses training words only, with 0 reserved for padding and 1 for unknown words. A compact dictionary converts common Franco spellings and selected Arabic renderings of English. It cannot cover arbitrary transliterations. Original-script features indicate Arabic, Latin, digits and clipped word length. The input cap of 100 tokens affects 16 samples, including three test samples. XLM-R also caps inputs at 256 subwords. For example, 3ayez becomes ▁3, aye, z. Only the first subword contributes to the language loss.

![Languages](outputs/tag_distribution.png)
![Sentiment](outputs/sentiment_distribution.png)

## 4. Model architectures
* Scratch. Word, learned positional and optional character projections feed two 128-dimensional encoder blocks. Four attention heads use scaled query-key products and padding masks. Residual connections, layer normalization and a 512-unit feed-forward layer complete each block. A causal decoder with cross-attention predicts tags from contextual memory. Masked mean pooling of encoder states predicts sentiment in a separately trained model. The encoder has bidirectional context even when decoder self-attention is causal.
* Separate. [XLM-R base](https://huggingface.co/FacebookAI/xlm-roberta-base) supplies the tokenizer and the first eleven frozen layers. Separate copies of layer twelve and task heads are fine-tuned. Word states predict tags. The first special token and a pooled character projection predict sentiment.
* Joint. Both heads update the same final encoder layer. Each batch sums mean cross-entropy over observed tokens and mean cross-entropy over observed sentence labels. Missing labels contribute no loss. The two corpora label different tasks, so shared training does not imply that every sentence has both annotations.

## 5. Training
Scratch runs used CPU, AdamW, batch 32, gradient clipping at 1, dropout 0.1 and at most six epochs with patience three. The primary ablation rate is 0.0003. The separate tuning run uses 0.001. Validation loss selects checkpoints. Partial fine-tuning targets the RTX 2050 with 4 GB VRAM. Frozen representations are reused in half precision. The final layer uses 0.00002 and heads use 0.0005, with batch 16 and patience two. Fit time includes evaluation and checkpointing. Shared encoding is reported separately and reused across compatible runs.

![Language loss](outputs/scratch/full/tag_loss.png)
![Sentiment loss](outputs/scratch/full/sent_loss.png)

## 6. Evaluation
Macro-F1 averages per-class F1 equally. The tagging score covers retained labeled tokens. The sentiment score covers labeled sentences. Comparisons below include only completed runs.

| Model | Setting | Token F1 | Sentiment F1 | Fit + evaluate (s) | Shared encoding (s) |
|---|---|---:|---:|---:|---:|
| scratch | full | 0.7716 | 0.3075 | 127.2 | 0.0 |
| scratch | no_chars | 0.7442 | 0.3581 | 103.7 | 0.0 |
| scratch | no_norm | 0.7877 | 0.3042 | 111.5 | 0.0 |
| separate | full | 0.9219 | 0.5040 | 38.6 | 20.8 |
| separate | no_chars | 0.9200 | 0.5091 | 38.3 | 20.8 |
| separate | no_norm | 0.9264 | 0.5029 | 38.6 | 20.8 |
| multi | full | 0.9178 | 0.5247 | 44.3 | 20.8 |
| multi | no_chars | 0.9146 | 0.5607 | 43.7 | 20.8 |
| multi | no_norm | 0.9225 | 0.5188 | 43.7 | 20.8 |
| tuning | scratch_lr001 | 0.8384 | 0.3991 | 92.2 | 0.0 |

## 7. Comparison and error analysis
The scratch learning rate of 0.001 reduced minimum validation loss from 0.4500 to 0.3631 for language and from 0.7000 to 0.6918 for sentiment. The sentiment validation loss rose after epoch two despite falling training loss, indicating overfitting. We keep the tuned run separate from the controlled ablations.

On the primary scratch run, removing normalization increased token F1 by 1.61 percentage points. Removing character features decreased token F1 by 2.75 points but increased sentiment F1 by 5.06 points. Only one seed was used. Vocabulary and initialization changes can also influence the scores. These differences do not establish a universal advantage.

The default scratch model detected only 1 of 159 positive tweets and 13 of 336 negative tweets. Always predicting the most frequent training sentiment gives about 0.281 macro-F1. The high neutral recall therefore masks weak recognition of opinionated text. For language identification, 43 of 4,209 test tokens were beyond the input cap. The error tables estimate sentence boundaries from punctuation and ignore OTHER when identifying language transitions. Only twelve transitions were classified as between sentences in the default scratch evaluation. Dialect-specific evaluation requires verified dialect labels.

![Sentiment errors](outputs/scratch/full/sent_sentiment_matrix.png)


### Matched evaluation and model trade-offs
![Comparison of test scores](outputs/comparison.png)

The original token comparison covers 4,166 scratch predictions and 4,164 XLM-R predictions. Two additional final tokens had no XLM-R prediction. We matched each test sequence to the source and compared all models on the same 4,164 labeled positions (outputs/common_tokens.csv). Full scratch scored 77.13%, separate XLM-R 92.19% and joint XLM-R 91.78%. The ranking was unchanged.

With all features, sharing layer 12 improved sentiment by 2.08 percentage points relative to separate training and reduced token F1 by 0.41 points. The joint model recognized 18 of 159 positive tweets, up from one for the baseline scratch model. Even so, most positive tweets went undetected. The separate model without normalization recorded the highest observed language F1 (92.64%). Joint training without character cues had the highest observed sentiment F1 (56.07%). These are descriptive test results from one seed, not a selection rule for deployment.

On transitions within a sentence, separate XLM-R correctly tagged 89.68% of 155 Arabic-script tokens, compared with 62.58% for scratch. Both XLM-R systems scored 91.26% on 206 Franco tokens at such transitions. The difference between GPU and CPU hardware prevents attributing the timing gap to architecture alone. Partial fine-tuning and cached hidden states also reduce computation.

### Example and interactive application
For "el movie كانت gamda gedan", both XLM-R systems recognized gamda and gedan as Arabic. Scratch labeled both as English. The speaker expresses praise, yet all three full systems predicted neutral. This example illustrates how accurate word tags can coexist with incorrect sentence sentiment. The Streamlit demo loads real checkpoints and displays the normalized form, word labels and sentence probabilities. Compare a positive example with its negated form and inspect the model scores.

### Test examples and loss curves
### Scratch
- المتجولون (reference neutral, prediction neutral)
- هاهاهاهاهاها (reference positive, prediction neutral)
- 😅✌🏻 (reference OTHER, prediction OTHER)
- nope (reference EN, prediction OTHER)
### Separate
![sent_loss](outputs/separate/full/sent_loss.png)
![tag_loss](outputs/separate/full/tag_loss.png)
- المصريين (reference neutral, prediction neutral)
- هاهاهاهاهاها (reference positive, prediction neutral)
- nope (reference EN, prediction EN)
- sec (reference OTHER, prediction AR)
### Multi
![joint_loss](outputs/multi/full/joint_loss.png)
- المصريين (reference neutral, prediction neutral)
- هاهاهاهاهاها (reference positive, prediction neutral)
- 😅✌🏻 (reference OTHER, prediction OTHER)
- nope (reference EN, prediction OTHER)

## 8. Conclusion
Model selection depends on the task. Language tagging and sentiment respond differently to preprocessing. Class imbalance and the mismatch between the two data sources limit generalization. A separate human-annotated mixed-language sample is needed to test both tasks on the same inputs. This report is provisional until the team supplies that sample and reviews the experiments.

## Reproducibility
See prepare_data.py, data/audit.json, train.py, train_top.py, analyze.py and outputs/comparison.csv. The team should review AI-assisted code, interpretations and sample outputs before submitting.
