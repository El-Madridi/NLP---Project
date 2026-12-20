# Data provenance
See [references](REFERENCES.md), sources.json and data/audit.json. The archive is for private local use. Do not publish raw social text or identifiers. Upstream redistribution conditions must be checked before sharing. The supplied ASTD and Sabty license files are in data/raw. No redistribution permission for other sources is assumed.

| Source | Role | Boundary |
|---|---|---|
| Sabty | Segmented AR, EN, OTHER | Fixed seed, deduplicated. Known segment boundaries simplify tagging. |
| ASTD | Negative, objective-as-neutral, positive | Official unbalanced indices. Excludes the mixed fourth category. |
| EESA | Egyptian mixed sentiment | Official partitions after conflict and overlap filtering. Not verified as Egyptian Arabizi. |
| TUNIZI | 300 test comments | No neutral references. Separate binary adaptation uses 2,624 other rows after exact normalized duplicate filtering. Near duplicates may remain. |
| SentiMix Hindi-English | 3,000 processed test rows | No Hindi-English task training. No claims of language exclusion during pretraining. |
| [Egyptian Reddit](https://huggingface.co/datasets/SeragAmin/Egyptian_Reddit_Egy_en_inline) | 300 unlabelled team prompts | Provenance per row. Excluded from model fitting. |

Regenerate primary data with sources.py and prepare_data.py in a working copy. The former verifies checksums and restores missing primary and transfer files. EESA and TUNIZI are bundled separately. Never fit or select models on the team sample.

## External transliteration
[Arabizi Transliteration](https://huggingface.co/datasets/arbml/Arabizi_Transliteration) is an external word list. Its sole published split is named train. We never fit on it. external_normalization.py removes duplicated pairs, ambiguous surface spellings and unaligned rows. The extra subset excludes forms in primary inputs and the v1/v2 lexicons. This is not an Egyptian sentiment set. The small hand-written fixtures remain regression checks only.
