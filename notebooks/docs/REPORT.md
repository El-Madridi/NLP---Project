# Arabic, English and Franco in social text

**Option 1 · Cross-Lingual Code-Switching Analyzer**  
Abdelrahman · Shahd · Loay · Waseel · Youssef

## 1. Introduction

What changes when word-level language identification and sentence sentiment share one multilingual encoder? An Arabic sentence can contain an English noun, Arabic written in Latin letters and a named entity. A single language tag for the whole sentence loses that information. The system returns one tag per token, a normalized sequence and a single sentiment prediction.

**The main result.** On common test positions, separate XLM-R classifiers scored highest for language identification among the three required full configurations. The shared model scored highest for sentiment. A character-based linear control surpassed all three on both metrics. This makes a useful case for keeping simple controls in a neural comparison.

![Matched performance](../../outputs/option1/models.png)

## Scope and evidence

The comparison uses 4,164 matched token positions and 1,829 sentiment examples. The tasks have different reference corpora. These results do not measure both tasks on the same naturally mixed posts.

**Human evaluation pending.** The separate 300-post sample has one recorded annotation requiring review, no completed independent pair and no adjudicated reference. Agreement and model scores on that sample are unavailable. Automated suggestions are excluded.

See notebooks 00–03 for data, implementation and evaluation, 04 for training, 05 for the application and research, and 06–07 for independent checks and packaging.

---

# Data and preprocessing

## 2. Dataset description

**Language identification.** Sabty et al. [1] provide 2,507 Arabic–English sequences. Their segmentation resolves intra-word switching. The pipeline uses the supplied boundaries for 777 mixed words and groups named entities, ambiguous items and other languages under OTHER. Evaluation therefore assumes better boundaries than a live tokenizer can always recover.

**Sentiment.** ASTD [2] contains 10,006 tweets. The pipeline preserves the published unbalanced split membership where possible. POS and NEG map to positive and negative. OBJ approximates neutral. The original NEUTRAL category, described as mixed, is excluded. This modified task conflates objectivity and neutrality.

|Split|Language sequences|Sentiment tweets|Combined|
|---|---:|---:|---:|
|Train|1,716|5,503|7,219|
|Validation|370|1,831|2,201|
|Test|355|1,829|2,184|
|Total|2,441|9,163|11,604|

Training sentiment counts are 4,010 neutral, 1,012 negative and 481 positive. Predicting neutral often can give a high accuracy while missing positive examples. Macro-F1 gives each class equal weight.

## 3. Preprocessing

Unicode and case normalization support duplicate detection. Training vocabulary construction excludes validation and test rows. Scratch reserves 0 for padding and 1 for unknown words. The language split uses seed 42. A dictionary maps spellings such as **3ayez → عايز**, **7aga → حاجة**, **كويسه → كويسة** and **موفي → movie**. Unrecognized spellings can remain unchanged. Negation, emoji and punctuation are retained.

The word cap is 100. XLM-R additionally caps input at 256 pieces. The fast tokenizer maps pieces back to words through word IDs. For example, the raw spelling 3ayez can split into ▁3, aye and z. Only the first piece receives the word label. Remaining pieces, special tokens and padding receive the ignored target −100.

## Independent sample protocol

The 300 held-out posts have 4,123 tokens and source references from the Egyptian Reddit mixed-language corpus [7]. Two annotators label the same fixed tokens independently. They record normalized forms, language, sentence sentiment and dialect where known. The protocol preserves both originals, calculates Cohen’s κ separately for words and sentences, then adjudicates conflicts before model evaluation. No release of these posts is claimed.

---

# Three modeling approaches

## 4. Model architectures

### A · Transformer from scratch

Word and position embeddings are added to a projection of four signals derived from the original spelling: Arabic letters, Latin letters, digits and clipped length. The default network uses width 128, four heads and two encoder blocks.

**Word IDs + features → encoder → masked decoder → language logits**

Each head projects queries, keys and values. It scales query–key products by the square root of head width, masks invalid positions before softmax, then weights values. Concatenated heads pass through a learned projection. Residual connections, layer normalization and feed-forward layers complete the block [3].

The decoder uses a triangular self-attention mask and cross-attends to the full bidirectional encoder. Consequently the overall tagger can access right context through memory. Sentiment uses a padding-aware mean of encoder states. Two checkpoints are trained independently. The implementation uses basic PyTorch operations rather than built-in Transformer or multi-head attention modules.

### B · Separate XLM-R fine-tuning

**SentencePiece → frozen layers 1–11 → task-specific layer 12 → task head**

Multilingual pretraining supplies representations for both scripts [4]. The frozen prefix is cached. Independent copies of the last layer are tuned for language and sentiment. This avoids interference in the tuned parameters but requires two task-specific forward passes at inference.

### C · Joint XLM-R

**Shared XLM-R → token head + pooled sentence head**

Both heads update one final encoder layer. The objective sums token and sentence cross-entropies, each normalized by its available label count. A task contributes zero when no corresponding labels are present. This allows learning across two differently annotated corpora without inventing missing targets.

### Additional controls

Character TF-IDF with balanced logistic regression uses two- to five-character features. A bidirectional LSTM provides a recurrent comparison. The linear tagger sees words individually, so it cannot disambiguate identical spellings through sentence context. Both controls clarify which benefits can be achieved without transformer pretraining.

---

# Training and validation

## 5. Model training

All three approaches use AdamW, seed 42, dropout and gradient clipping at norm 1. The full runs use normalization and spelling features. The lowest validation loss determines the saved checkpoint. A patience limit controls early stopping. A run can finish at the epoch cap before patience expires.

|Approach|Batch|Learning rate|Epoch cap|Patience|
|---|---:|---|---:|---:|
|Scratch|32|0.0003|6|3|
|Separate|16|0.00002 encoder, 0.0005 heads|5|2|
|Joint|16|0.00002 encoder, 0.0005 heads|5|2|

The lower encoder rate limits changes to pretrained representations while newly initialized heads adapt faster. Additional runs tested 0.001 for Scratch, 0.00001 and 0.00004 for separate fine-tuning, and sentiment weights 0.5 and 2 for a joint variant. These are sensitivity checks. Test scores were not used to select a checkpoint.

![Independent training curves](../../outputs/option1/training_curves.png)

In the independent repeat, the best epochs were 4 and 2 for Scratch tagging and sentiment, 5 and 2 for Separate, and 4 for Joint. Scratch sentiment validation loss rose from 0.710 to 0.879 after the best epoch, motivating checkpoint recovery. Joint loss aggregates two tasks, so its magnitude is not directly comparable to a single-head loss.

**Reproducibility.** The curves come from outputs/option1/repeat. Scratch test F1 in that run was 75.55% for tagging and 37.61% for sentiment on its own coverage. The following matched table uses the original deployed checkpoints. The repeat did not replace them.

---

# Matched test results

## 6. Model evaluation

For each class, F1 = 2TP / (2TP + FP + FN). We average over AR, EN and OTHER for language, and negative, neutral and positive for sentiment. Each score is a percentage. We intersect word positions across models before scoring. Truncation removed 45 of 4,209 reference positions from the shared comparison. The independent audit recomputes metrics from saved predictions.

|Model|Setting|Token macro-F1|Sentiment macro-F1|
|---|---|---:|---:|
|Scratch|Full|77.13%|30.75%|
|Scratch|No normalization|78.75%|30.42%|
|Scratch|No spelling features|74.38%|35.81%|
|Separate|Full|92.19%|50.40%|
|Separate|No normalization|92.59%|50.29%|
|Separate|No spelling features|92.00%|50.91%|
|Joint|Full|91.78%|52.47%|
|Joint|No normalization|92.25%|51.84%|
|Joint|No spelling features|91.40%|56.07%|

**Ablations.** Removing normalization increased tagging F1 slightly for all three models. Preserving the original spelling may retain script cues. Removing character features reduced tagging F1 but raised Joint sentiment by 3.60 percentage points. These are observed changes on this split, not universal effects.

## Examples from the test set

|Model|Correct token|Incorrect token · gold → predicted|
|---|---|---|
|Scratch|ana · AR|photo · EN → AR|
|Separate|ana · AR|haha · AR → OTHER|
|Joint|ana · AR|haha · AR → OTHER|

All three classified the positive example at sentiment evaluation row 355 as neutral, missing praise expressed through a quoted news-style statement. Correct positive examples occur at rows 392, 365 and 360 for Scratch, Separate and Joint respectively. IDs are relative to the evaluation export.

**Live example.** For “el movie كانت gamda gedan”, Separate and Joint predict AR / EN / AR / AR / AR. Scratch tags gamda and gedan as EN. All predict neutral, missing the likely Egyptian reading of “جامدة جدا” as praise. This demonstration has no independently adjudicated gold label.

---

# Architecture and failure modes

## 7. Model comparison

|Configuration|Token F1|Sentiment F1|Warm ms|Device|
|---|---:|---:|---:|---|
|TF-IDF|93.76%|57.84%|1.30|CPU|
|BiLSTM|81.89%|31.18%|4.03|CUDA|
|Scratch|77.13%|30.75%|7.61|CUDA|
|Separate|92.19%|50.40%|31.11|CUDA|
|Joint|91.78%|52.47%|9.45|CUDA|

Relative to Separate, Joint traded 0.41 points of language F1 for 2.08 points of sentiment F1. Its shared representation also avoided a second encoder pass. The linear control led this five-model comparison. Class balancing and character features differ across runs, so the architecture alone cannot explain the gap. BiLSTM exceeded Scratch on language identification but remained weak on sentiment.

**Compute.** The warm timings above come from the frozen inference benchmark. Different hardware means CPU and CUDA timings are not directly comparable. The independent CUDA repeat took 50.8 s for Scratch, 25.8 s for shared prefix encoding, then 38.7 s for Separate and 45.6 s for Joint. Peak allocated GPU memory was 197 MiB for Scratch, 1,428 MiB for prefix encoding and about 356 MiB during each fine-tuning stage. Caching trades host memory for less repeated computation.

## Where switches cause errors

The first reference language token after a change is the switch position. OTHER is skipped when tracking language. Sentence-ending punctuation approximates a boundary. Counts below are errors, with denominators in the column headings.

|Model|Within / 658|Between / 11|Arabic / 1,381|Franco / 1,436|
|---|---:|---:|---:|---:|
|Scratch|260|3|103|125|
|Separate|76|0|38|73|
|Joint|80|1|39|63|

Only eleven between-sentence events were observed. Zero errors for Separate do not demonstrate perfect generalization. Joint missed 80 of 658 within-sentence switches versus 165 of 3,495 non-switch positions. The first group is more than twice as error-prone.

Estimated Egyptian cues occurred at 1,010 positions. Scratch, Separate and Joint made 132, 37 and 39 errors there. The remaining 3,154 positions have unknown dialect. Cue matching is a heuristic and cannot support a comparison between confirmed dialect groups.

---

# Application and document assistant

## Interactive analysis

Run **python app.py** in the project environment. Enter a sentence, use a preset or upload UTF-8 TXT or CSV with a text column. Select models, press Analyze and inspect each prediction. The application accepts up to 50 rows per upload. It reports truncation and exposes token labels, switches, normalized forms, sentiment scores and downloadable results. Scores are uncalibrated.

![Streamlit comparison](../../outputs/option1/gpu_ui.png)

## Retrieval-augmented assistant

The assistant searches the bilingual APP_HELP.md guide. Character TF-IDF and keyword overlap are combined with multilingual E5 similarity. The interface displays retrieved sections. Qwen may order or compose evidence. If sentence verification fails, the system returns the source passage. With insufficient evidence it abstains.

|Top-1 retrieval|Development · 34|Additional · 16|
|---|---:|---:|
|TF-IDF|91.18%|100%|
|E5|73.53%|75%|
|Hybrid|100%|100%|

“How many subword tokens fit?” retrieves the length section, which specifies 100 input tokens and 256 XLM-R pieces. A question about a World Cup winner receives no match. In the 16-question composition check, 14 responses used evidence fallback and two abstained. No generated synthesis passed strict verification. Retrieval success therefore does not demonstrate reliable free-form generation.

---

# Robustness and transfer

## Controlled code switching

The stress test replaces eligible Arabic words with English translations at five rates on 350 ASTD examples, using three seeds. Full replacement changes about 14.66% of all tokens. Translation can change meaning, so the original labels are an approximation.

![Controlled switching](../../outputs/option1/robustness.png)

At maximum replacement, Scratch lost 4.29 sentiment F1 points, Separate lost 3.58 and Joint lost 3.19. Joint was least affected at this endpoint. The curves need not decline monotonically. This subset differs from the full test split.

## Zero-shot Hindi–English

Three additional models were evaluated on 3,000 Hinglish texts without using target labels for fine-tuning [5]. Multilingual pretraining may already contain Hindi. Intervals use 1,000 bootstrap draws from the confusion counts. Gaps compare English-majority or tied texts to Hindi-majority texts.

|Variant|Macro-F1|95% interval|Gap in points|
|---|---:|---:|---:|
|Adjusted|24.00%|22.70–25.32%|+9.96|
|Egyptian EESA|41.89%|40.60–43.16%|+10.32|
|Two layers|25.01%|23.52–26.44%|+9.23|

All three performed better in the English-heavy group. The difference may also reflect vocabulary, domain and label distribution. The experiment cannot isolate language ratio as a cause.

## 8. Conclusion

Separate and Joint XLM-R substantially improved tagging over Scratch. Sharing helped sentiment relative to Separate, but the balanced linear baseline was competitive enough to lead the five-model comparison. The next evidence needed is independent human evaluation on naturally mixed text, especially for dialect cues and nonliteral sentiment.

---

# Reproduction and attribution

## Evidence map

|Question|Local evidence|
|---|---|
|Data membership and counts|data/audit.json and data/real.jsonl|
|Matched comparisons|outputs/option1/scores.csv and outputs/matched_scores.csv|
|Repetition and curves|outputs/option1/repeat and training_summary.csv|
|Examples and switch groups|outputs/option1/tokens_examples.csv and tokens_errors.csv|
|Assistant checks|outputs/retrieval_methods.csv and qwen_composition_eval.csv|
|Research|outputs/option1/robustness.csv and outputs/zero_shot_statistics.csv|

Use the Python 3.11 environment described in README.md. Run **python app.py --check**, followed by **python app.py --run reproduce**. Run **python app.py --run audit_saved_results** to check all 43 stored configurations without retraining. The notebook source cells use the project loader in app.py. Start at 00_Main.ipynb.

## References and data provenance

1. Sabty, Mesabah, Çetinoğlu and Abdennadher (2021). Language Identification of Intra-Word Code-Switching for Arabic–English. Array 12.
2. Nabil, Aly and Atiya (2015). ASTD: Arabic Sentiment Tweets Dataset.
3. Vaswani et al. (2017). Attention Is All You Need.
4. Conneau et al. (2020). Unsupervised Cross-lingual Representation Learning at Scale. XLM-R base.
5. SemEval-2020 Task 9. Sentiment Analysis of Code-Mixed Social Media Text. Hindi–English subset via the Code-Mix mirror.
6. Multilingual E5 Small and Qwen2.5 0.5B Instruct model cards [6]. See REFERENCES.md for links.
7. SeragAmin. Egyptian_Reddit_Egy_en_inline, public source references retained per sample. No rights to redistribute raw posts are assumed.

## AI assistance and accountability

OpenAI ChatGPT / Codex, project development sessions, December 2026. Assistance included implementation, experiments, analysis, debugging, documentation and report preparation. See AI_USAGE.md. Automated labels do not count as human judgments. Each member must verify their own contributions, understand the implementation and confirm compliance with course rules. The team record and independent annotation remain unconfirmed.
