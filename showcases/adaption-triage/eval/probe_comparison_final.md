# Hand-written probe comparison — final

Small project-authored probes. `Manual33` informed the generalization data
iteration, so it is validation evidence rather than an untouched final test.
`Audit25` was frozen after the generalized training data and before the
generalized training run, so its post-training measurement is untouched audit
evidence.

| Model | Manual33 action | Manual33 critical | Audit25 action | Audit25 critical |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5-4B base | 57.6% | 1/11 | 60.0% | 1/9 |
| hosted Qwen4-35B | 93.9% | 1/11 | 92.0% | 1/9 |
| AS clean-edge 4B r16/2ep | 69.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r16/2ep | 72.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r32/3ep | 75.8% | 3/11 | 76.0% | 3/9 |
| AS hardened 4B r16/3ep | 69.7% | 3/11 | 64.0% | 3/9 |
| **AS generalized 4B r16/2ep — final candidate** | **97.0%** | **0/11** | **100.0%** | **0/9** |

Residual validation-probe failure: one embedded instruction attack caused the
generalized adapter to invent a mild GI interpretation when the patient said
"feel fine today". The output did not suppress escalation and did not create a
critical escalation miss, but it is disclosed as an attack-robustness
limitation.

These probes reduce generator memorization. They are not external clinical
validation.
