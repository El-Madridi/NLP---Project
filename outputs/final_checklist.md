# Final code-delivery checklist

## Completed and verified
- [x] 59 embedded modules compile and five implementation notebooks pass schema validation.
- [x] All 12 controlled suite receipts independently validated against exact code/input/output hashes; full suite Resume completed without retraining. Force-mode dispatch tested without overwriting frozen checkpoints.
- [x] Weighted loss records independently audited for half/double; model selection criterion documented.
- [x] Independently recomputed accuracy and macro-F1 for all 43 saved matched configurations across 4,164 common word positions and 1,829 sentiment test sentences.
- [x] Six raw primary/transfer data sources match upstream SHA-256; original LF bytes restored and Git configuration prevents Windows conversion.
- [x] Independently rebuilt primary data from raw sources; derived dataset SHA-256 matches original.
- [x] All pinned pretrained weights and dependencies downloaded; CPU and CUDA environments passed dependency consistency checks. CUDA tensor operation passed on RTX 3050.
- [x] 35 unit tests passed; enhanced Streamlit AppTest passed after correcting assistant submission and covers analysis, clear, comparison, download control, research, and TF-IDF assistant rejection.
- [x] All 11 selectable trained models passed live dashboard-versus-engine inference comparison, including Logistic Regression and Character CNN.
- [x] Independent Franco normalization evaluation rerun; V3 improves exact conversion but still has low absolute word accuracy.
- [x] Matched ablations for V3/V2/raw, character features and weighting verified; preserved actual frozen predictions.
- [x] Fresh CPU benchmark for 11 selectable models, same 24 texts and two Torch threads; unified final_comparison.csv includes frozen accuracy/F1 and fresh timing/RSS. Egyptian EESA model matched metrics are deliberately blank.
- [x] Fresh 9,000 zero-shot predictions with bootstrap confidence intervals; challenge analysis and flagged translation cases documented.
- [x] Three RAG retrieval methods reevaluated on development and additional questions; hybrid best on these fixed splits.
- [x] Additional strict Qwen composition evaluation: 14 full-evidence fallbacks, 2 no-match rejections, 0 verified free-generation drafts. Expected retrieval, grounding and reference-coverage proxies all correct. No claim of human quality validation.
- [x] Root README, requirements entry point, detailed findings, consolidated tables and master notebook prepared.

## Final acceptance
- [x] Created separate fresh CPU environment, installed 98 locked dependencies offline and passed dependency check.
- [x] Offline acceptance of actual final ZIP passed in fresh Python 3.11 CPU environment: 681 entries and CRC, exact data reconstruction, 43 saved configurations, 35 unit tests, 11 live models, and actual RAG retrieval/grounding. See CodeSwitch-submission.final-verify.log. SHA-256: 13FF711E54FA5429507862BBC0D41CF8EDBE0D99E2CAD3304F22579DD23034A7. The archived checklist was captured before acceptance; the verification log is authoritative for the exact final archive.
- [!] Browser E2E test blocked at Microsoft Edge launch: TargetClosedError/crashpad pipe error within execution sandbox. Real Streamlit server did start; enhanced AppTest passed, and parser/inference/export-control tests cover core logic. This is not a browser E2E pass; Run browser_check on unrestricted desktop to confirm actual upload/download.

## Outside code integration
Human labeling/agreement, actual member sign-off, report and slides remain separate team work. Do not treat AI labels as human annotations. Existing training results were preserved, not misrepresented as newly trained. Free-generation assistant is not reliable on the strict test and deliberately uses evidence fallback.

- Master notebook executed and saved: all 7 code cells contain successful outputs; final benchmark and transfer tables present; no error outputs. Jupyter kernel shutdown emitted a non-zero status after saving, independently validated notebook contents.
