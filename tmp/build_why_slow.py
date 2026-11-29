"""Build a descriptive slowdown audit from archived evidence, without CI execution."""
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BASE = Path('evaluation/results')
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def valid_runs(d, arm):
    result = {}
    for r in d.get('run_records', []):
        if r.get('arm') != arm or r.get('conclusion') != 'success':
            continue
        if not all(r.get(k) is True for k in ('comparable', 'protocol_valid', 'required_checks_pass')):
            continue
        if not isinstance(r.get('workflow_elapsed_seconds'), (int, float)):
            continue
        n = r.get('repeat')
        if n not in result or r.get('run_attempt', 1) > result[n].get('run_attempt', 1):
            result[n] = r
    return result if set(result) == {1, 2, 3} and len({r.get('run_id') for r in result.values()}) == 3 else {}

records = {}
counts = []
slow = []
for root in sorted(BASE.glob('eval-member-*/published/trials')):
    ds = [read(p) for p in sorted(root.glob('r*.json'))]
    complete = sum(d.get('status') == 'COMPLETE' for d in ds)
    eligible = []
    for d in ds:
        records[d['evaluation_id']] = d
        if d.get('status') != 'COMPLETE' or any(d.get(k, {}).get('decision') != 'APPLY' or d.get(k, {}).get('validation') != 'PASS' for k in ('ci_cost', 'rag')):
            continue
        rr = {a: valid_runs(d, a) for a in 'ABC'}
        if not all(rr.values()):
            continue
        sources = {r.get('source_commit_sha') for runs in rr.values() for r in runs.values()}
        if sources != {d.get('selected_source_commit')}:
            continue
        med = {a: statistics.median(r['workflow_elapsed_seconds'] for r in rr[a].values()) for a in 'ABC'}
        eligible.append(med)
        if med['C'] > med['A'] or med['C'] > med['B']:
            slow.append((d, med))
    counts.append((root.parts[2], len(ds), complete, len(eligible), sum(x['C'] > x['A'] for x in eligible), sum(x['C'] > x['B'] for x in eligible), sum(x['C'] > max(x['A'], x['B']) for x in eligible)))

out = ['# Why Arm C was slower than Arms B and A', '',
'Evidence audit date: 29 November 2026. A = original workflow; B = CI-Cost; C = RAG + LLM.', '',
'## 1. Confirmed findings and meaning of confirmation', '',
'The archived measurements confirm that C has higher median active workflow time in the cases listed below. Raw GitHub job/step timestamp records identify where additional time was observed, and saved workflow patches establish what changed. These are confirmed observations. They do not establish every underlying causal mechanism: package-server speed, cache hits/misses, runner contention, and network behavior require additional evidence. We do not label those explanations as confirmed.', '',
'This audit reads published trial JSON, raw run/job JSON, and candidate artifacts. These are execution records; it does not assume full console logs are available. No new hosted runs were executed. The snapshot is partial and may change as batches continue.', '',
'## 2. Population and comparison rules', '',
'Use all available published trials, without removing slow cases or selecting on favorable outcomes. The main comparison requires COMPLETE status, APPLY/PASS for B and C, three distinct successful comparable repetitions (1–3) per A/B/C arm, passing protocol/required checks, and one matching pinned source commit. Summarize each arm by its median active workflow seconds. NO_CHANGE cases are excluded from this applied-transformation comparison; they belong in overall coverage accounting.', '',
'| Member | Published cases | COMPLETE | Eligible A/B/C | C slower than A | C slower than B | C slower than both |',
'|---|---:|---:|---:|---:|---:|---:|']
for row in counts:
    out.append('| ' + ' | '.join(map(str, row)) + ' |')
out += ['', 'Counts are archived cases, not the number of assigned repositories or distinct CI dispatches. COMPLETE cases can contain NO_CHANGE decisions, so COMPLETE and eligible comparison counts differ.', '',
'## 3. Detailed evidence from four slower cases', '',
'Cases below were selected to illustrate distinct timing patterns, not to estimate their prevalence. Step medians summarize the same named job/step across the three repetitions. Step medians do not sum to the median workflow duration, especially with parallel jobs. Timestamps have second-level precision.', '']

explanations = {
'eval-member-02-r0008': ('Timeout-only change did not shorten successful work', 'The C patch only adds timeout-minutes: 5 to the two jobs. All measured C runs finish successfully below this limit; it does not activate a timeout. The ruff check/format step medians remain zero seconds at the recorded precision. Confirmed: C is slower in the measurements, but the proposed policy does not reduce the successful execution workload. The extra seconds are not evidence that a timeout setting itself slows the linter; the underlying platform/timing variation remains unresolved.'),
'eval-member-01-r0166': ('Submodule retrieval dominates despite dependency caching', 'The Get Submodules step has medians A=432 s, B=415 s, C=478 s. C also records a Cache dependencies median of 2 s. Confirmed: the dominant observed increase is in submodule retrieval, and the new dependency-cache step does not remove that work. Do not claim that the cache caused the submodule slowdown: network/server conditions are not isolated by these records.'),
'eval-member-01-r0105': ('Dependency installation and strong variation between repetitions', 'For the releasedbg matrix job, Install apt dependencies has medians A=34 s, B=25 s, C=91 s. Setup xmake medians are A=50 s, B=52 s, C=52 s. Confirmed: installation is a major observed location of additional C time, whereas xmake setup remains similar. All three arms also vary substantially between repetitions. Cache temperature, apt server speed, and runner performance are possible explanations, not established causes.'),
'eval-member-02-r0360': ('Added conda cache did not produce a net workflow saving', 'The C patch inserts actions/cache@v4 after Setup conda and before Install dependencies, with Unix and Windows package paths. All three C workflow durations exceed all three A durations. For the Windows Python 3.11 job, Install dependencies medians are A=115 s, B=153 s, C=164 s. Confirmed: C adds cache-related work and does not eliminate installation; the overall measured result is slower. A cache miss, ineffective path, or archive overhead must not be asserted as the complete cause without cache output and per-run critical-job accounting. Matrix jobs overlap, so a sum of job or step increases is not the workflow elapsed increase.'),
}
for eid, (title, explanation) in explanations.items():
    d = records[eid]
    member = eid.split('-r')[0]
    root = BASE / member / eid
    rr = {a: valid_runs(d, a) for a in 'ABC'}
    med = {a: statistics.median(r['workflow_elapsed_seconds'] for r in rr[a].values()) for a in 'ABC'}
    out += [f'### {eid}: {d["repo_id"]}', '', f'**{title}.** {explanation}', '',
            f'Workflow medians: A={med["A"]:g} s; B={med["B"]:g} s; C={med["C"]:g} s. C is {(med["C"] / med["A"] - 1) * 100:.2f}% slower than A and {(med["C"] / med["B"] - 1) * 100:.2f}% slower than B.', '',
            '| Arm | Repeat 1: run ID / seconds | Repeat 2: run ID / seconds | Repeat 3: run ID / seconds |', '|---|---|---|---|']
    for a in 'ABC':
        out.append('| ' + a + ' | ' + ' | '.join(f'{rr[a][i]["run_id"]} / {rr[a][i]["workflow_elapsed_seconds"]:g}' for i in (1,2,3)) + ' |')
    out += ['', '**Raw step evidence:**', '', '| Arm | Job | Step | Median seconds | Observations |', '|---|---|---|---:|---:|']
    evidence = []
    for a in 'ABC':
        steps = defaultdict(list)
        for r in rr[a].values():
            for p in root.glob(f'repositories/*/runs/{r["run_id"]}/attempt-{r.get("run_attempt", 1)}/jobs.json'):
                evidence.append(p)
                for j in read(p):
                    for s in j.get('steps', []):
                        if s.get('started_at') and s.get('completed_at'):
                            duration = (datetime.fromisoformat(s['completed_at'].replace('Z','+00:00')) - datetime.fromisoformat(s['started_at'].replace('Z','+00:00'))).total_seconds()
                            steps[(j['name'], s['name'])].append(duration)
        chosen = sorted(steps, key=lambda k: statistics.median(steps[k]), reverse=True)[:5]
        chosen += [k for k in steps if 'cache' in k[1].lower() and k not in chosen]
        for job, step in chosen:
            v = steps[(job, step)]
            out.append(f'| {a} | {job} | {step} | {statistics.median(v):g} | {len(v)} |')
    out += ['', '**Evidence paths:**', '', f'- Published trial: `{BASE / member / "published/trials" / (eid.split("-r")[1].join(["r", ".json"]))}`']
    for p in evidence:
        out.append(f'- Raw job/step timestamps: `{p.as_posix()}`')
    for p in root.glob('repositories/*/candidates/C/*'):
        if p.name in ('candidate.json','change.patch','optimized.yml','workflow.diff','change.diff'):
            out.append(f'- Candidate evidence: `{p.as_posix()}`')
    out.append('')

out += ['## 4. Research interpretation', '',
'The confirmed finding is that a valid, admitted workflow transformation does not guarantee faster successful execution. Recorded regressions occur alongside unchanged dominant work, slower dependency/submodule steps, added cache operations, and substantial variation between repetitions. These observations support diagnosing the location of slowdowns; they do not support assigning every regression to an optimizer defect.', '',
'Initial queue delay is recorded separately from active workflow time and cannot directly explain a regression in that active-time metric. Retrieval and model-generation latency also occur outside hosted CI and must not be presented as the cause of increased CI execution time. Report absolute seconds together with percentages: a 7-second increase from 7 to 14 seconds is a 100% slowdown, although the absolute change is small.', '',
'## 5. Additional research question', '',
'**RQ4 — Slowdown diagnosis:** In cases where RAG + LLM is slower than the original workflow or CI-Cost, which jobs and steps account for the observed time increase, and what workflow changes and run conditions accompany it?', '',
'This extends RQ3 on performance variation. It asks an observational question supported by archived evidence; a causal question would require controlled follow-up experiments.', '',
'## 6. Additional objectives', '',
'1. Identify C-versus-A and C-versus-B regressions using complete comparable repetitions and retain all eligible outcomes.',
'2. Locate additional execution time using per-job and per-step records, workflow patches, and repeated-run variability.',
'3. Distinguish confirmed timing observations from explanations that require cache outputs, console logs, or controlled reruns.',
'4. Assess whether proposed transformations address the dominant observed workload and document cases where policy changes or caching do not deliver net execution savings.', '',
'## 7. Additional contribution wording', '',
'> **Evidence-based slowdown analysis:** An auditable analysis linking workflow regressions to archived job and step timings, candidate transformations, and repeated-run variability, with an explicit distinction between measured slowdown locations and unverified causal explanations.', '',
'Use this contribution after completing the documented audit. Do not claim a validated causal taxonomy, cache-hit analysis, or frequency of underlying causes from these four illustrative cases.', '',
'## 8. Full eligible regression inventory', '',
'This table retains every eligible case where C is slower than either reference. It is descriptive; the four detailed examples do not explain all rows.', '',
'| Evaluation | Repository | A median s | B median s | C median s | C slower vs A s | C slower vs B s |',
'|---|---|---:|---:|---:|---:|---:|']
for d, m in slow:
    out.append(f'| {d["evaluation_id"]} | {d["repo_id"]} | {m["A"]:g} | {m["B"]:g} | {m["C"]:g} | {m["C"]-m["A"]:+g} | {m["C"]-m["B"]:+g} |')
out += ['', 'A negative difference in one reference column means C is faster than that reference while slower than the other. Counts and examples use the local archived snapshot, not live GitHub state.', '',
'Reproduction: `python tmp/build_why_slow.py` regenerates this document from local artifacts. No outcome-filtered summary CSV is used.']
Path('why-slow.md').write_text('\n'.join(out)+'\n', encoding='utf-8')
print('Wrote why-slow.md;',len(slow),'eligible regression cases;',len(out),'lines')
for c in counts:
    print(c)
