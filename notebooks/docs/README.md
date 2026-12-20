# Option 1 | CodeSwitch AI
Use Python 3.11 in .venv311. Choose its kernel, run the five core notebooks in order and expand the implementation cells when needed. The %%project cells register source without running training. Save edits and restart the kernel to reload.
- 01_Data.ipynb covers data, preprocessing and subword alignment.
- 02_Models.ipynb demonstrates masking and live inference from the three models.
- 03_Evaluation.ipynb reads outputs/option1, with matched comparisons, ablations and errors.

- 04_Training_Comparison.ipynb covers training curves, timings and architecture comparisons.
- 05_Demo_Bonus.ipynb demonstrates live inference, RAG, robustness and zero-shot transfer.

Run these commands at the project root.
- python app.py starts the local UI.
- python app.py --annotation starts team annotation. Read GUIDE_AR.md first.
- python app.py --run evaluate_team evaluates available human files.
- python app.py --check compiles embedded modules.
- python app.py --run replica trains independent checkpoints in outputs/option1/repeat and requires a new output directory.
- python app.py --run assess re-evaluates all nine checkpoints without training.
- python app.py --run pipeline --core retrains the main models and overwrites their outputs. Back them up first.
- python app.py --run reproduce runs the test suite and team readiness check.

The original outputs/comparison.csv predates this evaluation. For matched comparisons use outputs/option1/scores.csv. Never treat automated drafts as team labels. See TEAM_CONTRIBUTIONS.md for actual member sign-off. Keep private samples and qualitative outputs local.

The consolidated `00_Main.ipynb` presents the saved evidence without retraining. `python app.py --run suite --resume` skips only hash-verified completed trials; `--force-retrain` overwrites the chosen trial group. A CPU-only Python 3.11 virtual environment is supported via `requirements.txt`. The repository root README contains the offline packaging and audit steps.

## Team notebooks
- [Evaluation and benchmark](../06_Team_Evaluation.ipynb) reviews the stored metrics, CPU benchmark, zero-shot intervals and Qwen evidence checks.
- [Private submission](../07_Team_Submission.ipynb) checks the packaging rules. Run All never builds or extracts the archive.

Run commands from the project root with the project environment active. The CPU benchmark uses a separate process and does not change the device of the Streamlit application.
