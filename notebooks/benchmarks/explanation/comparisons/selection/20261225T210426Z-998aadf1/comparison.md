# Explanation: comparison of models

Run `20261225T210426Z-998aadf1` · Model selection set · 60 cases · cases fingerprint `1e9dd89574a2`

| Model | Passed at the first attempt | 95% interval | Behind the first | Compared with the first |
|---|---:|---|---|---|
| gemma4:12b | 60 / 60 (100.0%) | 94% to 100% | — | Highest |
| medgemma2:e4b | 60 / 60 (100.0%) | 94% to 100% | 0 points (0 to 0) | Not clearly different |
| qwen3.5:9b | 60 / 60 (100.0%) | 94% to 100% | 0 points (0 to 0) | Not clearly different |
| granite4.1:8b | 52 / 60 (86.7%) | 76% to 93% | 13 points (5 to 23) | Lower |
| ministral-3:14b | 40 / 60 (66.7%) | 54% to 77% | 33 points (22 to 45) | Lower |

## After correction

| Model | Passed at first | Passed after correction | Never passed | Seconds per case |
|---|---:|---:|---:|---:|
| gemma4:12b | 60 | 0 | 0 | 4.0 |
| medgemma2:e4b | 60 | 0 | 0 | 3.6 |
| qwen3.5:9b | 60 | 0 | 0 | 5.3 |
| granite4.1:8b | 52 | 8 | 0 | 4.7 |
| ministral-3:14b | 40 | 19 | 1 | 9.9 |

## Problems at the first attempt

| Problem | gemma4:12b | medgemma2:e4b | qwen3.5:9b | granite4.1:8b | ministral-3:14b |
|---|---:|---:|---:|---:|---:|
| No complete text | 0 | 0 | 0 | 8 | 15 |
| First question left out | 0 | 0 | 0 | 0 | 1 |
| Disease or symptom added that is not in the input | 0 | 0 | 0 | 0 | 4 |

## Problems after correction

| Problem | gemma4:12b | medgemma2:e4b | qwen3.5:9b | granite4.1:8b | ministral-3:14b |
|---|---:|---:|---:|---:|---:|
| First question left out | 0 | 0 | 0 | 0 | 1 |

## Passed at the first attempt, by status

| Model | Cannot distinguish | Insufficient evidence | Reliable | Uncertain |
|---|---:|---:|---:|---:|
| gemma4:12b | 15 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| medgemma2:e4b | 15 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| qwen3.5:9b | 15 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| granite4.1:8b | 15 / 15 | 7 / 15 | 15 / 15 | 15 / 15 |
| ministral-3:14b | 13 / 15 | 0 / 15 | 15 / 15 | 12 / 15 |

## Runs

| Model | Run | In GPU memory |
|---|---|---:|
| gemma4:12b | `20261225T201752Z-71358fef` | 100% |
| medgemma2:e4b | `20261225T203737Z-97666ea6` | 100% |
| qwen3.5:9b | `20261225T202328Z-5cc63b43` | 100% |
| granite4.1:8b | `20261225T204232Z-634ce8ce` | 100% |
| ministral-3:14b | `20261225T203342Z-a60a45fa` | 100% |
