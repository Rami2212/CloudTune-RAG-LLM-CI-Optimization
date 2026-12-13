# RAG data and setup

## What is in the RAG

The retrieval dataset is generated from `knowledge/extracted_patterns.jsonl` and experiment records under `research-data/experiments/` and `research-data/scenario-experiments/`.

| Record type |  Count | Description |
| --- |-------:| --- |
| `pattern` |     16 | Literature-derived CI optimization patterns and their evidence, conditions, and source details. |
| `experiment_example` |     49 | Experiments marked `pattern_satisfied: true` |
| **Total retrieval-eligible records** | **65** | Every record is approved for retrieval. |


## Full RAG record structure

Each line in `research-data/rag/rag_dataset.jsonl` is one JSON document. The following are the full current structures; artifact keys and experiment metrics vary by record.

### Pattern document

```json
{
  "document_id": "pattern:<pattern_id>",
  "record_type": "pattern",
  "pattern_id": "<pattern_id>",
  "title": "<pattern title>",
  "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
  "evidence_scope": "literature_report_and_analyst_example",
  "rag_status": "approved_for_rag",
  "retrieval_eligible": true,
  "text": "<searchable pattern text with literature example contents>",
  "pattern": {"<pattern fields below>": "..."},
  "artifacts": {"before": {"sha256": "...", "encoding": "utf-8", "content": "..."}},
  "experiment_document_ids": ["experiment:<case_id>"]
}
```

The nested `pattern` fields in this build are: `pattern_id`, `paper_id`, `title`, `mechanism`, `status`, `extraction_status`, `research_question`, `optimization_question`, `preconditions`, `contraindications`, `affected_checks`, `implementation_notes`, `evidence_type`, `sources`, `expected_direction`, `safety_tests`, `reported_result`, `method`, `scope`, `success_status`, `example`, and `related_pattern_ids`. The `reported_result` contains `finding`, `metrics`, `pdf_pages`, and `locator`; each `sources` entry contains `title`, `url`, `year`, and `locator`. The cleaned `example` contains `origin`, `format`, `source_artifact_note`, and available before/after/diff SHA-256 hashes.

### Experiment-example document

```json
{
  "document_id": "experiment:<case_id>",
  "record_type": "experiment_example",
  "pattern_id": "<pattern_id>",
  "title": "<pattern and outcome title>",
  "evidence_scope": "<evidence scope>",
  "rag_status": "approved_for_rag",
  "retrieval_eligible": true,
  "text": "<searchable experiment summary and file contents>",
  "pattern_satisfied": true,
  "outcome": "scenario_passed",
  "experiment": {"<experiment fields below>": "..."},
  "runs": [{"<per-run measurements and checks>": "..."}],
  "artifacts": {"before": {"sha256": "...", "encoding": "utf-8", "content": "..."}}
}
```

The nested `experiment` fields in this build are: `case_id`, `record_kind`, `split`, `pattern_id`, `pattern_satisfied`, `rag_admission`, `outcome` (omitted if inconclusive), `evidence_scope`, `arms`, `elapsed_savings_percent`, `realized_optimization_savings_percent`, `min_savings_percent`, `limitations`, `safe_for_repository_use`, `runtime_improved`, `required_status_validated`, `real_repo_optimization_verified`, `direct_speedup_claimed`, `no_change`, `absence_window_seconds`, `required_job_names`, `required_checks_source`, `run_ids`, `before_sha256`, `after_sha256`, `patch_sha256`, `model`, and `review`. `arms` contains `baseline` and `optimized` measurements; exact metrics depend on the experiment. `review` may be empty.

Each object in `runs` may contain: `experiment_id`, `pattern_id`, `arm`, `repeat_index`, `warmup`, `cache_regime`, `run_id`, `run_attempt`, `event`, `status`, `conclusion`, `started_at_utc`, `completed_at_utc`, `completed_at`, `workflow_elapsed_seconds`, `sum_job_runtime_seconds`, `initial_queue_seconds`, `job_names`, `job_outcomes`, `required_checks_pass`, `protocol_valid`, `failure_reason`, `assertions`, `events`, `cache_hits`, `first_failure_seconds`, `missed_failures`, `missed_failure_rate`, `held_out_mae_seconds`, `simulated_elapsed_seconds`, `simulated_work_seconds`, `scenario_pass`, and `model` when present.

Pattern_satisfied: true means the example passed all applicable pattern acceptance checks, including correctness and measured runtime improvement. Separate fields such as runtime_improved record individual check outcomes.

### Artifacts and omitted metadata

Each optional artifact entry has `sha256`, `encoding`, and `content`. Common artifact keys are `before`, `after`, and `diff`; scenario records may also contain `workflow_change.diff`, `before_policy.yml`, and `after_policy.yml`. Binary content is `null` with `encoding: "binary"`. Local artifact references/paths and repository identifiers are omitted. The builder also removes the requested fields `local_outcome`, `llm`, `reasons`, `protocol`, `pattern_satisfaction_scope`, repo/commit identifiers, and path metadata recursively.

## Embedding model and process

- **Embedding model:** `BAAI/bge-m3`, run locally with Sentence Transformers. No hosted embedding API is used.
- **Vector size:** 1,024 dimensions; vectors are normalized.
- **Input:** only each approved record's `text` field is embedded. The full cleaned record is retained as JSON metadata.
- **Chunking:** default 1,024 tokenizer tokens per chunk with 128-token overlap; the model supports up to 8,192 tokens. Each chunk is embedded separately.
- **Revision:** the embed script resolves the model's `main` revision to a fixed Hugging Face commit and stores it, so searches can use the matching revision.

## Supabase database


| Table | Contents |
| --- | --- |
| `cloudtune_rag_documents` | One row per RAG record: document ID/type, pattern ID, title, searchable content, full JSON record, source hash, embedding model/revision, and chunk settings/count. |
| `cloudtune_rag_chunks` | One row per text chunk: document ID/index, chunk text, token count, and `vector(1024)` embedding. |
