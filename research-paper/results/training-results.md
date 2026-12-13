# Training results

This summary covers 16 patterns.

## Results by pattern

“Mean decrease” is baseline median minus optimized median; positive means faster. Percentages are the arithmetic mean of qualifying cases' individual percentage decreases. Repository rows use workflow elapsed time.

| Pattern | Code examples | Mean runtime decrease vs. without pattern (seconds; %) |
| --- |--------------:|-------------------------------------------------------:|
| P-LIT-GHA-CACHE |             4 |                                     +11.00 s (+13.23%) |
| P-LIT-FAIL-FAST |             3 |                                       +4.50 s (+0.93%) |
| P-LIT-CANCEL-STALE |             3 |                                       +2.50 s (+0.90%) |
| P-LIT-CHANGE-FILTER |             3 |                                      +8.00 s (+20.78%) |
| P-LIT-CUSTOM-TIMEOUT |             3 |                                     +12.50 s (+18.31%) |
| P-LIT-HISTORY-TIMEOUT |             3 |                                       +1.00 s (+4.85%) |
| P-LIT-PRIORITIZE |             3 |                                      +1.00 s (+29.17%) |
| P-LIT-SELECT |             3 |                                      +1.00 s (+33.33%) |
| P-LIT-BAZEL-DEPS |             3 |                                      +1.00 s (+33.33%) |
| P-LIT-ENV-CACHE |             3 |                                      +1.00 s (+25.00%) |
| P-LIT-UNAFFECTED-STEPS |             3 |                                      +1.00 s (+33.33%) |
| P-LIT-SMELL-REPAIR |             3 |                                      +1.00 s (+29.17%) |
| P-LIT-UNUSED-OUTPUTS |             3 |                                      +1.00 s (+25.00%) |
| P-LIT-DISTRIBUTED-CACHE |             3 |                                      +34.50 s (+9.87%) |
| P-LIT-CONFIG-REUSE |             3 |                                     +38.00 s (+27.90%) |
| P-LIT-UNUSED-DEP-SKIP |             3 |                                      +1.00 s (+25.00%) |

These are development pattern-test results used to select RAG examples, not final evaluation results.