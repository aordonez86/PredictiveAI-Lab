# ENTROPY WATCH synthetic evaluation

Evidence label: **synthetic**

| Scenario | Samples | Health failure | First alert | MCV lower bound | Dependence flag |
| --- | ---: | --- | ---: | ---: | --- |
| healthy | 8192 | False | — | 0.9337 | False |
| biased | 8192 | True | 813 | 0.2601 | False |
| stuck_run | 8192 | True | 2755 | 0.8992 | False |
| periodic | 8192 | False | — | 0.9595 | True |

## Restart-prefix diagnostic

- Streams: 4
- Duplicate prefixes: 1
- Result: FLAG

RCT and APT are health tests. MCV, autocorrelation and exact-prefix outputs are separately labelled diagnostics. The benchmark does not validate a physical entropy source.
