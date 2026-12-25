# Symptom extraction: comparison of models

Run `20261225T083215Z-1e22d932` · Model selection set · 160 cases · cases fingerprint `a90fde01316c`

| Model | F1 | 95% interval | Behind the first | Compared with the first |
|---|---:|---|---|---|
| gemma4:12b | 0.935 | 0.908 to 0.960 | — | Highest F1 |
| qwen3.5:9b | 0.928 | 0.905 to 0.948 | 0.008 (-0.023 to 0.036) | Not clearly different |
| ministral-3:14b | 0.917 | 0.885 to 0.945 | 0.019 (-0.015 to 0.054) | Not clearly different |
| medgemma2:e4b | 0.903 | 0.866 to 0.936 | 0.032 (0.004 to 0.062) | Lower |
| granite4.1:8b | 0.875 | 0.836 to 0.909 | 0.061 (0.026 to 0.098) | Lower |

## Errors

| Model | Present symptoms found | Denied symptoms found | Present and denied confused | Not in the text | Unusable answers | Seconds per case |
|---|---:|---:|---:|---:|---:|---:|
| gemma4:12b | 97.6% | 96.1% | 0 | 27 | 0 | 0.56 |
| qwen3.5:9b | 96.5% | 92.1% | 1 | 36 | 0 | 0.81 |
| ministral-3:14b | 94.6% | 93.4% | 1 | 35 | 0 | 0.99 |
| medgemma2:e4b | 94.6% | 94.7% | 0 | 41 | 2 | 0.54 |
| granite4.1:8b | 93.3% | 93.4% | 1 | 58 | 0 | 0.54 |

## F1 per group

| Model | Simple complaints | With denied symptoms | Symptoms of others or from the past | Longer accounts | Informal, with typing errors |
|---|---:|---:|---:|---:|---:|
| gemma4:12b | 0.960 | 0.990 | 0.800 | 0.959 | 0.892 |
| qwen3.5:9b | 0.937 | 0.960 | 0.833 | 0.934 | 0.942 |
| ministral-3:14b | 0.952 | 0.965 | 0.842 | 0.893 | 0.825 |
| medgemma2:e4b | 0.926 | 0.992 | 0.775 | 0.893 | 0.857 |
| granite4.1:8b | 0.946 | 0.932 | 0.592 | 0.856 | 0.833 |

## Runs

| Model | Run | In GPU memory |
|---|---|---:|
| gemma4:12b | `20261224T210849Z-f0275559` | 100.0% |
| qwen3.5:9b | `20261224T210652Z-88171d4a` | 100.0% |
| ministral-3:14b | `20261224T211152Z-59eafae5` | 100.0% |
| medgemma2:e4b | `20261224T211341Z-f61db606` | 100.0% |
| granite4.1:8b | `20261224T211524Z-8c2d04c1` | 100.0% |
