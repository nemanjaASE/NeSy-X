# Symptom extraction: comparison of prompts

Run `20261225T083209Z-28b40fd7` · Model selection set · 160 cases · cases fingerprint `a90fde01316c`

## Average over 5 models

| Prompt | F1 | 95% interval | Change from thesis-10 | Compared with thesis-10 |
|---|---:|---|---|---|
| thesis-10 | 0.891 | 0.866 to 0.914 | — | Reference |
| thesis-0 | 0.887 | 0.861 to 0.911 | -0.004 (-0.015 to +0.008) | Not clearly different |
| extended-12 | 0.911 | 0.890 to 0.932 | +0.021 (+0.011 to +0.031) | Better |
| revised-10 | 0.902 | 0.878 to 0.924 | +0.011 (-0.004 to +0.025) | Not clearly different |
| revised-0 | 0.887 | 0.862 to 0.910 | -0.004 (-0.023 to +0.015) | Not clearly different |

## Effect of the rules and the examples

| Added | Compared prompts | Change in F1 (95% interval) | Result |
|---|---|---|---|
| Revised rules, no examples | revised-0 with thesis-0 | -0.000 (-0.020 to +0.019) | Not clearly different |
| Revised rules, ten examples | revised-10 with thesis-10 | +0.011 (-0.004 to +0.025) | Not clearly different |
| Ten examples, thesis rules | thesis-10 with thesis-0 | +0.004 (-0.008 to +0.015) | Not clearly different |
| Ten examples, revised rules | revised-10 with revised-0 | +0.015 (+0.002 to +0.028) | Better |
| Rule and two examples: only the patient, only now | extended-12 with thesis-10 | +0.021 (+0.011 to +0.031) | Better |

## Average F1 per group of cases

| Prompt | Simple complaints | With denied symptoms | Symptoms of others or from the past | Longer accounts | Informal, with typing errors |
|---|---:|---:|---:|---:|---:|
| thesis-10 | 0.941 | 0.962 | 0.649 | 0.910 | 0.842 |
| thesis-0 | 0.928 | 0.969 | 0.645 | 0.924 | 0.843 |
| extended-12 | 0.944 | 0.968 | 0.768 | 0.907 | 0.870 |
| revised-10 | 0.929 | 0.961 | 0.735 | 0.912 | 0.892 |
| revised-0 | 0.904 | 0.944 | 0.736 | 0.904 | 0.893 |

## Every model

| Model | Prompt | F1 | 95% interval | Change from thesis-10 | Compared with thesis-10 | Present and denied confused | Unusable answers | Seconds per case |
|---|---|---:|---|---|---|---:|---:|---:|
| gemma4:12b | thesis-10 | 0.913 | 0.884 to 0.941 | — | Reference | 0 | 0 | 0.57 |
| gemma4:12b | thesis-0 | 0.906 | 0.876 to 0.934 | -0.007 (-0.024 to +0.009) | Not clearly different | 0 | 0 | 0.88 |
| gemma4:12b | extended-12 | 0.935 | 0.908 to 0.960 | +0.022 (+0.008 to +0.038) | Better | 0 | 0 | 0.56 |
| gemma4:12b | revised-10 | 0.934 | 0.905 to 0.960 | +0.021 (-0.001 to +0.043) | Not clearly different | 0 | 0 | 0.88 |
| gemma4:12b | revised-0 | 0.889 | 0.852 to 0.923 | -0.024 (-0.061 to +0.011) | Not clearly different | 0 | 0 | 0.71 |
| granite4.1:8b | thesis-10 | 0.862 | 0.824 to 0.896 | — | Reference | 1 | 0 | 0.54 |
| granite4.1:8b | thesis-0 | 0.872 | 0.834 to 0.906 | +0.010 (-0.014 to +0.033) | Not clearly different | 1 | 1 | 0.66 |
| granite4.1:8b | extended-12 | 0.875 | 0.836 to 0.909 | +0.013 (-0.002 to +0.028) | Not clearly different | 1 | 0 | 0.54 |
| granite4.1:8b | revised-10 | 0.872 | 0.835 to 0.906 | +0.010 (-0.015 to +0.037) | Not clearly different | 3 | 0 | 0.57 |
| granite4.1:8b | revised-0 | 0.880 | 0.844 to 0.913 | +0.018 (-0.015 to +0.052) | Not clearly different | 2 | 0 | 0.52 |
| medgemma2:e4b | thesis-10 | 0.892 | 0.855 to 0.925 | — | Reference | 1 | 1 | 0.92 |
| medgemma2:e4b | thesis-0 | 0.882 | 0.845 to 0.917 | -0.009 (-0.045 to +0.025) | Not clearly different | 1 | 2 | 1.53 |
| medgemma2:e4b | extended-12 | 0.903 | 0.866 to 0.936 | +0.011 (-0.008 to +0.030) | Not clearly different | 0 | 2 | 0.54 |
| medgemma2:e4b | revised-10 | 0.881 | 0.845 to 0.914 | -0.011 (-0.030 to +0.009) | Not clearly different | 0 | 1 | 0.46 |
| medgemma2:e4b | revised-0 | 0.889 | 0.855 to 0.919 | -0.003 (-0.037 to +0.031) | Not clearly different | 1 | 2 | 1.18 |
| ministral-3:14b | thesis-10 | 0.889 | 0.856 to 0.918 | — | Reference | 1 | 0 | 1.04 |
| ministral-3:14b | thesis-0 | 0.875 | 0.843 to 0.905 | -0.013 (-0.032 to +0.006) | Not clearly different | 1 | 0 | 1.17 |
| ministral-3:14b | extended-12 | 0.917 | 0.885 to 0.945 | +0.028 (+0.008 to +0.050) | Better | 1 | 0 | 0.99 |
| ministral-3:14b | revised-10 | 0.908 | 0.876 to 0.938 | +0.020 (-0.013 to +0.053) | Not clearly different | 0 | 0 | 1.01 |
| ministral-3:14b | revised-0 | 0.878 | 0.841 to 0.910 | -0.011 (-0.051 to +0.027) | Not clearly different | 0 | 0 | 1.21 |
| qwen3.5:9b | thesis-10 | 0.899 | 0.872 to 0.924 | — | Reference | 1 | 0 | 0.79 |
| qwen3.5:9b | thesis-0 | 0.900 | 0.870 to 0.928 | +0.001 (-0.028 to +0.029) | Not clearly different | 1 | 0 | 1.13 |
| qwen3.5:9b | extended-12 | 0.928 | 0.905 to 0.948 | +0.029 (+0.011 to +0.049) | Better | 1 | 0 | 0.81 |
| qwen3.5:9b | revised-10 | 0.914 | 0.885 to 0.941 | +0.015 (-0.015 to +0.043) | Not clearly different | 1 | 0 | 0.78 |
| qwen3.5:9b | revised-0 | 0.899 | 0.869 to 0.926 | -0.000 (-0.033 to +0.031) | Not clearly different | 0 | 0 | 0.97 |
