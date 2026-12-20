# Model usage
Offline classroom demo for short, public social text. No decisions about people should rely on these uncalibrated outputs.

| Choice | Training | Limit |
|---|---|---|
| Scratch | Separate training, two custom encoder blocks, four heads and causal decoder for tags | Word OOV, 100 positions |
| Separate | XLM-R layer 12 and task-specific heads | Two forward passes |
| Joint | Shared layer 12, masked task losses | Negative transfer possible |
| Adjusted | Validation-calibrated logit offsets | Label prior may shift |
| V2 | Lexical normalization, tuned rate | Dictionary coverage varies |
| Two layers | Last two layers, best validation sentiment seed | Selection bias, also inspect mean and SD |
| EESA | Mixed Egyptian comments | Sentiment only |

XLM-R truncates at 256 pieces. Frozen prefix activations in training use reduced precision, full inference can differ slightly. Metrics on segmented corpora do not imply equivalent raw-text performance. The standalone preview uses approximate transliteration and is the input transform only for the dedicated v3 checkpoint. Logistic regression, byte CNN and BiLSTM are experimental controls. Recurrent code packs padded sequences. Compare a 24-byte CNN with a separate 24-character CNN. The latter preserves individual ASCII and Arabic code points and maps other symbols to one unknown ID.

Architecture diagrams are saved under outputs as scratch_architecture.png, separate_architecture.png and joint_architecture.png. Review cost.csv for single-row timings with loading excluded.

## New application choices
The linear model restores its vocabulary, IDF, coefficients and intercepts from NPZ without loading pickle code. The Unicode CNN uses the raw token for convolution and normalized input for the BiLSTM word embedding. V3 was trained with the approximate preview rules, while v1 and v2 inputs remain unchanged. The preview on the analysis page is a suggestion for other models. Checkpoint performance is in outputs/matched_scores.csv.
