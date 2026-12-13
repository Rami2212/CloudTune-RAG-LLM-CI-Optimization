# 4 Results and Analysis

Arm A denotes the original workflow, Arm B denotes CI-Cost, and Arm C denotes RAG + LLM.

## 4.1 Overview of Results

The dataaset includes 4000 records: complete A/B/C records and records with failures. Timing comparisons use only complete, paired records because incomplete records lack measurements for all three arms.

| Recorded outcome                                   | Share of repository rows |
|----------------------------------------------------|-------------------------:|
| Complete                                           |                   81.70% |
| Failures, rejections, no-change and other outcomes |                   18.30% |


## 4.2 Performance Evaluation

For repository i, let A_i, B_i, and C_i be its median elapsed seconds. Percentage saving for candidate X against reference Y is:

`saving_i(X versus Y) = 100 × (Y_i − X_i) / Y_i`.

A positive value indicates a reduction, a negative value indicates a slowdown, and zero indicates an exact tie in the stored medians. The same calculation applies separately to runner seconds. The mean percentage gives equal weight to each repository. Aggregate saving is `100 × (ΣY_i − ΣX_i) / ΣY_i`, which gives longer reference workflows more weight.

### Elapsed and runner times

| Arm | Mean repository median elapsed (s) | Median repository median elapsed (s) | Mean repository median runner (s) | Median repository median runner (s) |
| --- | ---: | ---: | ---: | ---: |
| A — Original | 132.82 | 83.00 | 275.29 | 130.00 |
| B — CI-Cost | 130.15 | 83.00 | 271.03 | 124.00 |
| C — RAG + LLM | 116.19 | 76.00 | 250.59 | 108.00 |

These are summaries of per-repository medians, not summaries of all individual trial durations. Workflow elapsed time counts only periods when at least one job was running, excluding idle gaps. Summed job runtime adds all job execution durations, counting concurrent jobs separately.

| Comparison | Mean elapsed saving | Median elapsed saving | Mean runner saving | Aggregate elapsed saving | Aggregate runner saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| B versus A | 3.32% | 3.30% | 3.33% | 2.01% | 1.55% |
| C versus A | 13.41% | 12.50% | 12.12% | 12.52% | 8.97% |
| C versus B | 10.39% | 8.33% | 9.05% | 10.72% | 7.54% |


## 4.3 Comparison with Existing Solutions

CI-Cost is the existing optimization comparator represented by Arm B. Arm A provides the original workflow reference, while Arm C represents the combined RAG + LLM approach. The CSV supports the following paired comparison within the selected complete subset:

| Comparison | Candidate faster | Candidate slower | Exact median ties |
| --- | ---: | ---: | ---: |
| B versus A | 84.79% | 15.21% | 0.00% |
| C versus A | 87.56% | 9.22% | 3.23% |
| C versus B | 82.03% | 11.06% | 6.91% |

C has lower elapsed medians than B in 82.03% of retained complete comparisons and achieves a 10.39% mean repository-level reduction.

The largest retained C-versus-B percentage reductions are:

| Repository | B median elapsed (s) | C median elapsed (s) | Reduction |
| --- | ---: | ---: | ---: |
| wpovernight/woocommerce-pdf-invoices-packing-slips | 40 | 14 | 65.00% |
| prometheus/docs | 64 | 24 | 62.50% |
| thoughtindustries/helium | 159 | 91 | 42.77% |
| auth0/ruby-auth0 | 63 | 38 | 39.68% |
| mstange/samply | 524 | 327 | 37.60% |

## 4.4 Statistical Analysis

The unit of analysis is a repository, using its median of three comparable repetitions per effective arm. All paired summaries use the same complete records. Incomplete records are excluded from timing comparisons rather than assigned zero execution time.

| Repository-level elapsed saving | B versus A | C versus A | C versus B |
| --- | ---: | ---: | ---: |
| Mean | 3.32% | 13.41% | 10.39% |
| Median | 3.30% | 12.50% | 8.33% |
| Sample standard deviation | 7.93 percentage points | 12.40 percentage points | 11.23 percentage points |
| First quartile | 1.56% | 4.87% | 2.50% |
| Third quartile | 6.25% | 19.35% | 15.00% |
| Minimum | −40.00% | −15.12% | −20.00% |
| Maximum | 20.00% | 67.44% | 65.00% |

Quartiles use linear interpolation at the 25th and 75th percentiles. The mean C-versus-B saving exceeds the median, indicating that larger improvements raise the average. The aggregate reduction of 10.72% differs from the 10.39% mean because it weights repositories by reference elapsed time.

## 4.5 Discussion

### 4.5.1 Key Findings

- In the retained complete subset, C reduces mean repository-level elapsed time by 13.41% against A and 10.39% against B.
- The corresponding aggregate runner-time reductions are 8.97% and 7.54%, indicating that workflow-duration improvements and summed job-runtime improvements differ.
- CI-Cost yields a mean elapsed saving of 3.32% against A in this subset.
- C is slower than B in 11.06% of retained comparisons and tied in 6.91%.

### 4.5.2 Addressing Research Questions

| Research question | Evidence available from this CSV | Supported interpretation                                                                                                                                                                                       |
| --- | --- |----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| RQ1 — Execution time: How does RAG + LLM compare with original workflows and CI-Cost in median workflow execution time? | Per-repository median elapsed seconds for complete paired comparisons | C achieves mean per-repository elapsed savings of 13.41% against A and 10.39% against B; median savings are 12.50% and 8.33%, respectively, within the dataset.                                                |
| RQ2 — Runner usage: How does RAG + LLM affect summed job runtime compared with original workflows and CI-Cost? | Per-repository median summed job runtime for complete paired comparisons | C has mean repository median runner time of 250.59 seconds, compared with 275.29 for A and 271.03 for B. Reductions calculated from sums of repository medians are 8.97% against A and 7.54% against B.        |
| RQ3 — Performance variation: How do the frequency and magnitude of improvements, slowdowns, and ties vary across repositories? | Paired elapsed-time classifications and the distribution of percentage savings | C is faster than B in 82.03% of retained comparisons, slower in 11.06%, and tied in 6.91%. C-versus-B savings range from −20.00% to 65.00%, with a median of 8.33% and an interquartile range of 2.50%–15.00%. |

