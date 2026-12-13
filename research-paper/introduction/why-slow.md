# Why Arm C was slower than Arms B and A in some trials



The archived measurements confirm that C has higher median active workflow time in several trials. Raw GitHub job/step timestamp records identify where additional time was observed, and saved workflow patches establish what changed. These are confirmed observations.

## Factors associated with slower workflows

The measurements suggest several factors that may help explain slower active workflow times in some trials:

- **Limited reduction in existing work:** Some changes adjust limits or introduce caching while the main successful-work steps continue to run. In these situations, the change may offer little time saving, and any added overhead can affect the overall result.
- **Submodule and dependency retrieval:** These steps account for substantial active time in some workflows, and caching other parts of the workflow may not reduce that time. Network or package-server conditions could also play a part, though the available records cannot confirm their effect.
- **Dependency installation and runner variability:** Installation time is higher in some measurements even when other setup and build steps remain similar. Variation across repetitions suggests that package-server speed, cache state, or runner performance may contribute, but the measurements do not identify a single explanation.
- **Cache activity alongside continued installation:** Cache retrieval and save steps add some work, while dependencies may still need to be installed. The records do not establish whether cache misses, cache paths, or critical-path effects account for the observed workflow differences. Because matrix jobs overlap, step durations cannot simply be added to explain elapsed workflow time.

## Research interpretation

The confirmed finding is that a valid, admitted workflow transformation does not guarantee faster successful execution. Recorded regressions occur alongside unchanged dominant work, slower dependency/submodule steps, added cache operations, and substantial variation between repetitions. These observations support diagnosing the location of slowdowns; they do not support assigning every regression to an optimizer defect.

Initial queue delay is recorded separately from active workflow time and cannot directly explain a regression in that active-time metric. Retrieval and model-generation latency also occur outside hosted CI and must not be presented as the cause of increased CI execution time. 
