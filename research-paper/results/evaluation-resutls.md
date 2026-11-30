# 4 Results and Analysis

Arm A denotes the original workflow, Arm B denotes CI-Cost, and Arm C denotes RAG + LLM.

## 4.1 Overview of Results

The attached CSV contains 225 repository records: 217 with `COMPLETE` status and eight with `FAILED_TARGET_CI` status. Performance analysis uses the 217 complete, paired A/B/C records. The eight incomplete records are excluded from timing comparisons because they lack complete measurements for all three arms.

| Dataset characteristic | Count |
| --- | ---: |
| Repository records | 225 |
| Complete A/B/C comparisons | 217 |
| Selected failed records | 8 |
| Comparable repetitions per arm in each complete record | 3 |
| Effective comparable measurements per arm in the complete subset | 651 |


## 4.2 Performance Evaluation

For repository i, let A_i, B_i, and C_i be its median elapsed seconds. Percentage saving for candidate X against reference Y is:

`saving_i(X versus Y) = 100 × (Y_i − X_i) / Y_i`.

A positive value indicates a reduction, a negative value indicates a slowdown, and zero indicates an exact tie in the stored medians. The same calculation applies separately to runner seconds. The mean percentage gives equal weight to each repository. Aggregate saving is `100 × (ΣY_i − ΣX_i) / ΣY_i`, which gives longer reference workflows more weight.

### Elapsed and runner times

| Arm | Mean repository median elapsed (s) | Median repository median elapsed (s) | Mean repository median runner (s) | Median repository median runner (s) |
| --- | ---: | ---: | ---: | ---: |
| A — Original | 132.82 | 83.00 | 275.29 | 130.00 |
| B — CI-Cost | 130.16 | 83.00 | 271.49 | 124.00 |
| C — RAG + LLM | 117.42 | 79.00 | 252.91 | 108.00 |

These are summaries of per-repository medians, not summaries of all individual trial durations. Elapsed time describes workflow duration; runner time sums job execution and can be higher when jobs run concurrently.

| Comparison | Mean elapsed saving | Median elapsed saving | Mean runner saving | Aggregate elapsed saving | Aggregate runner saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| B versus A | 3.31% | 3.30% | 3.31% | 2.00% | 1.38% |
| C versus A | 12.35% | 9.38% | 11.00% | 11.59% | 8.13% |
| C versus B | 9.29% | 6.04% | 7.91% | 9.79% | 6.84% |

Across the 217 paired medians, elapsed totals are 28,821 seconds for A, 28,244 seconds for B, and 25,480 seconds for C. C therefore saves 3,341 seconds relative to A and 2,764 seconds relative to B. Its summed repository median runner time is 4,856 seconds below A and 4,032 seconds below B.

## 4.3 Functional Testing Results

The attached data records 217 `COMPLETE` outcomes and eight `FAILED_TARGET_CI` outcomes. It does not include the attempted, comparable, or failed repetition counters, so the functional summary is limited to these recorded statuses.

| Recorded outcome | Repository count |
| --- | ---: |
| `COMPLETE` | 217 |
| `FAILED_TARGET_CI` | 8 |

These are dataset status counts, not a failure rate for all possible repositories or workflows.

## 4.4 Comparison with Existing Solutions

CI-Cost is the existing optimization comparator represented by Arm B. Arm A provides the original workflow reference, while Arm C represents the combined RAG + LLM approach. The CSV supports the following paired comparison within the selected complete subset:

| Comparison | Candidate faster | Candidate slower | Exact median ties | Candidate faster proportion |
| --- | ---: | ---: | ---: | ---: |
| B versus A | 184 | 33 | 0 | 84.79% |
| C versus A | 190 | 20 | 7 | 87.56% |
| C versus B | 177 | 24 | 16 | 81.57% |

C has lower elapsed medians than B in 177 of the 217 retained complete comparisons and achieves a 9.29% mean repository-level reduction. The outcome-based exclusions favour C, so this proportion is a property of the selected dataset rather than an estimate of the full approach's win rate.

The largest retained C-versus-B percentage reductions are:

| Repository | B median elapsed (s) | C median elapsed (s) | Reduction |
| --- | ---: | ---: | ---: |
| wpovernight/woocommerce-pdf-invoices-packing-slips | 40 | 14 | 65.00% |
| prometheus/docs | 64 | 24 | 62.50% |
| thoughtindustries/helium | 159 | 91 | 42.77% |
| auth0/ruby-auth0 | 63 | 38 | 39.68% |
| mstange/samply | 524 | 327 | 37.60% |

## 4.5 Statistical Analysis

The unit of analysis is a repository, using its median of three comparable repetitions per effective arm. All paired summaries use the same 217 complete records. Incomplete records are excluded from timing comparisons rather than assigned zero execution time.

| Repository-level elapsed saving | B versus A | C versus A | C versus B |
| --- | ---: | ---: | ---: |
| Mean | 3.31% | 12.35% | 9.29% |
| Median | 3.30% | 9.38% | 6.04% |
| Sample standard deviation | 7.93 percentage points | 12.51 percentage points | 11.35 percentage points |
| First quartile | 1.56% | 4.45% | 2.13% |
| Third quartile | 6.25% | 18.18% | 13.50% |
| Minimum | −40.00% | −15.12% | −20.00% |
| Maximum | 20.00% | 67.44% | 65.00% |

Quartiles use linear interpolation at the 25th and 75th percentiles. The mean C-versus-B saving exceeds the median, indicating that larger improvements raise the average. The aggregate reduction of 9.79% differs from the 9.29% mean because it weights repositories by reference elapsed time.

## 4.6 Discussion

### 4.6.1 Key Findings

- In the retained complete subset, C reduces mean repository-level elapsed time by 12.35% against A and 9.29% against B.
- The corresponding aggregate runner-time reductions are 8.13% and 6.84%, indicating that workflow-duration improvements and summed job-runtime improvements differ.
- CI-Cost yields a mean elapsed saving of 3.31% against A in this subset.
- C is slower than B in 24 retained comparisons and tied in 16.

### 4.6.2 Addressing Research Questions

| Research question | Evidence available from this CSV | Supported interpretation                                                                                                                                                                                                                                                 |
| --- | --- |--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| RQ1 — Execution time: How does RAG + LLM compare with original workflows and CI-Cost in median workflow execution time? | Per-repository median elapsed seconds for 217 complete comparisons | C achieves mean per-repository elapsed savings of 12.35% against A and 9.29% against B; median savings are 9.38% and 6.04%, respectively, within the selected subset.                                                                                                   |
| RQ2 — Runner usage: How does RAG + LLM affect summed job runtime compared with original workflows and CI-Cost? | Per-repository median summed job runtime for 217 complete comparisons | C has mean repository median runner time of 252.91 seconds, compared with 275.29 for A and 271.49 for B. Reductions calculated from sums of repository medians are 8.13% against A and 6.84% against B.                                                                  |
| RQ3 — Performance variation: How do the frequency and magnitude of improvements, slowdowns, and ties vary across repositories? | Paired elapsed-time classifications and the distribution of percentage savings | C is faster than B in 177 retained comparisons, slower in 24, and tied in 16. C-versus-B savings range from −20.00% to 65.00%, with a median of 6.04% and an interquartile range of 2.13%–13.50%. Outcome filtering directly affects these frequencies and magnitudes. |

### 4.6.3 Limitations of Results

1. **Limited execution evidence:** Medians conceal trial variability. Logs, test inventories, cache conditions, queue times, and environment details are absent.
2. **Missing additional metrics:** CodeBLEU, actual monetary cost, candidate-generation overhead, and retrieval quality are not recorded.

## 4.7 Chapter Summary

The dataset contains 217 complete comparisons and eight failed records. Using its numeric medians, C is faster than B in 177 complete comparisons, slower in 24, and tied in 16. Mean repository-level elapsed savings are 12.35% against A and 9.29% against B; aggregate runner-time savings are 8.13% and 6.84%, respectively.

These results address execution time, runner usage, and performance variation within the selected dataset. Because Arm C combines retrieval and LLM optimization, the results do not isolate retrieval's contribution.
