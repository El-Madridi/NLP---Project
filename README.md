# CodeSwitch AI — Cross-Lingual Code-Switching Analyzer

**Private review copy.** Read [the report](notebooks/docs/REPORT.pdf) and open [the walkthrough](notebooks/00_Main.ipynb). The held-out team sample is unlabelled in this archive. No human agreement or team-test score is claimed. Do not redistribute raw posts.

For independent annotation, each reviewer opens notebooks/docs/Team_Annotation.html locally on a separate device. Use a distinct code, work without suggestions and export a JSONL backup before closing. The adjudicator imports both completed files, resolves outstanding fields and exports labels_FINAL.jsonl. Keep both originals unchanged. Put the three files in data/team, then run python app.py --run evaluate_team on the private working copy. Agreement, differences, final metrics and subgroup counts go to outputs/team. Refresh the report before final submission.

## Quick start (Windows, Python 3.11)

The five core notebooks in `notebooks/01_Data.ipynb` through `05_Demo_Bonus.ipynb` contain the real project modules. Start with `notebooks/00_Main.ipynb` for the consolidated results walkthrough; it does not retrain or modify checkpoints. `app.py` loads the embedded modules.

1. Install Python 3.11. Create `.venv311` at the repository root (`py -3.11 -m venv .venv311`).
2. Activate `./.venv311/Scripts/Activate.ps1` and install `python -m pip install -r requirements.txt`. For NVIDIA CUDA 12.4, install `torch==2.6.0+cu124` first from `https://download.pytorch.org/whl/cu124`, then use `notebooks/setup/requirements-lock.txt` as the requirements file. The bundled `notebooks/setup/Install.cmd` is the CUDA setup path.
3. If `pretrained/` was not included in the submission, run `python app.py --run weight_fetch`. All weights must match `data/manifests/weights.json`. An offline submission already includes these files. `python app.py --run sources` verifies raw data and fetches missing sources only.
4. Run `python app.py --check`, `python app.py --run final_checks`, and `python app.py --run reproduce` to verify code and checkpoints. Human annotation evaluation remains pending until actual independent team labels exist.
5. Run `python app.py` (or `notebooks/setup/Run_Demo.cmd` on Windows) to launch the live application.

## Training and evaluation

- `python app.py --run suite --resume` — use hash-verified completed trials; retrain missing or stale trials only.
- `python app.py --run suite --force-retrain v3` — retrain the specified controlled trial group. Back up outputs first; force mode overwrites checkpoints.
- `python app.py --run pipeline --core` — resumable core training; `--force-retrain` bypasses existing receipts. Never use test metrics as an optimization target.
- `python app.py --run assess` — evaluate the nine primary frozen checkpoints.
- `python app.py --run unified` — compare frozen models on identical original positions, with predictions and per-model metrics.
- `python app.py --run insights` — regenerate comparative interpretation and error examples from existing outputs.
- `python app.py --run rag_synthesis_eval` — evaluate Qwen's verified composition on the additional question split; report fallbacks separately.

## Results and limitations

- Primary models: scratch Transformer, separately trained XLM-R heads, and multitask XLM-R. Extra baselines include TF-IDF + Logistic Regression and character/Unicode CNN variants.
- Use `outputs/matched_scores.csv` for the matched 4,164-token / 1,829-sentiment-sentence comparison. `outputs/option1/scores.csv` contains the primary controlled ablations. Old tables use differing scoring protocols; do not combine them as identical experiments.
- `outputs/suite/scores.csv` compares identical V3, V2, raw, character and task-weight settings. The training objective is the mean batch objective; validation uses unweighted cross-entropy for task-weight trials, or macro-F1 for class-weighted experiments. A training CE component can be class-weighted; do not interpret it as plain CE when class weights are active.
- External Franco word accuracy is low; preview rules are not a general Arabic transliterator. `outputs/arabizi_independent.csv` records independent accuracy and CER.
- The documentation assistant offers TF-IDF, multilingual E5 and hybrid retrieval. Qwen orders/synthesizes retrieved evidence, and explicitly falls back when generated text fails grounding. Exact evidence coverage and embedding similarity are proxies, not human evaluations.
- Human annotation and final report/slides are separate team deliverables. Never treat AI draft labels as human annotations. See `notebooks/docs/AI_USAGE.md` and `TEAM_CONTRIBUTIONS.md` for disclosure and required sign-off.

## Submission

The source repository excludes large pretrained checkpoints. The offline ZIP must include `pretrained/`, trained `outputs/`, source notebooks, data, and setup/documentation. Run `python app.py --run package_submission` after validation. Use private sharing only; do not include secrets, virtual environments, generated draft labels, caches, or private annotations.

See [detailed documentation](notebooks/docs/README.md), [data sources](notebooks/docs/DATA_SOURCES.md), [model cards](notebooks/docs/MODEL_CARDS.md) and [references](notebooks/docs/REFERENCES.md).

Run `python app.py --run audit_saved_results` to independently recompute all 43 matched saved configurations without loading models; this checks stored predictions but is not a live inference test.
Verify the resulting archive in an independent environment with `python app.py --run verify_archive`; it creates a new extracted working directory and runs offline acceptance gates without modifying the original project.
For an additional frozen zero-shot comparison and bootstrap confidence intervals, run `python app.py --run transfer_statistics`. It writes predictions and statistics separately from the original results; subgroup differences are associative, not causal.
If the instructor's computer has no NVIDIA GPU, use `notebooks\setup\Install.cmd --cpu` (or the manual standard requirements path).

Optional real browser acceptance: install `python -m pip install -r requirements-test.txt` and run `python app.py --run browser_check`. The test uses installed Microsoft Edge or Chrome on Windows; choose a particular browser with `CODESWITCH_BROWSER_CHANNEL`. It covers text, CSV/TXT upload, download, model comparison including Character CNN, research tab and the documentation assistant.

Use `CODESWITCH_RAG_DEVICE=cuda` only if CUDA is available and enough VRAM is free; the default is portable CPU inference. In the 16-question strict composition evaluation, all 14 answerable questions used a full-evidence fallback, while two out-of-scope questions were rejected. No free-generation draft passed the exact-coverage gate. See `outputs/qwen_composition_eval.csv`.

Run `python app.py --run benchmark_live` for a comparable 24-text CPU deployment benchmark with cold-load time, warm latency and sampled process RSS. RSS is process-level memory, not model parameter size; allocator reuse and OS caching affect readings.

The consolidated deployment table is `outputs/final_comparison.csv`: matched frozen accuracy/F1 together with new CPU benchmark latency and sampled RSS for the eleven selectable models. The EESA-only Egyptian model is not scored in the matched table; its matched metric fields remain blank rather than comparing different test datasets.

## Team notebooks
- [Evaluation and benchmark](notebooks/06_Team_Evaluation.ipynb) reviews the stored metrics, CPU benchmark, zero-shot intervals and Qwen evidence checks.
- [Private submission](notebooks/07_Team_Submission.ipynb) checks the packaging rules. Run All never builds or extracts the archive.

Run commands from the project root with the project environment active. The CPU benchmark uses a separate process and does not change the device of the Streamlit application.
