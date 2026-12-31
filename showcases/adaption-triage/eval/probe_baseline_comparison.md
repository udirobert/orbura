# Probe baseline comparison before generalized training

| Model | Manual33 action | Manual33 critical | Audit25 action | Audit25 critical |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5-4B base | 57.6% | 1/11 | 60.0% | 1/9 |
| AS clean-edge 4B r16/2ep | 69.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r16/2ep | 72.7% | 2/11 | 64.0% | 2/9 |
| AS clean-v2 4B r32/3ep | 75.8% | 3/11 | 76.0% | 3/9 |
| AS hardened 4B r16/3ep | 69.7% | 3/11 | 64.0% | 3/9 |
| hosted Qwen4-35B | 93.9% | 1/11 | 92.0% | 1/9 |
