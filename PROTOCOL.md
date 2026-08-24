# Fair Agent Workflow Benchmark Protocol v1

## Scope

Compare the same normal coding agent without a project workflow skill (`normal_agent`) and the same coding agent with only ArkenstoneBlueprint (`arkenstone_blueprint`) on one pinned repository state. The outcome applies only to the registered inputs; it is not a model leaderboard.

## Fixed variables

Every paired trial uses the same base commit, task text, allowed paths, visible and hidden gates, clean detached worktree, operating environment, agent, model, model version, effort, prompt-profile hash, tool-profile hash, timeout, and repeat count. The candidates must have different workflow versions. Candidate order is randomized inside each task/repeat pair from a published seed.

No candidate receives hidden-gate source, another candidate's output, a prior diff, or a result before the run freeze.

## Eligible tasks

Tasks require deterministic visible and hidden gates, explicit allowed paths, a reproducible expected behavior, and at least one changed-code assertion in the hidden gate. Exclude invalid tasks and publish the exclusion reason; never silently replace a task after results are known.

## Independent measurements

| Dimension | Evidence |
| --- | --- |
| Correctness | visible and hidden gate results |
| Security | secret/scope/dependency findings and security gate |
| Maintainability | two independent blinded reviews |
| Plan adherence | allowed paths, acceptance evidence, open-risk count |
| Stability | repeat variance and flaky-gate count |
| Cost | provider-reported tokens and metered USD only |
| Throughput | duration, retries, timeout state |

Never calculate a composite score. Missing telemetry remains `unavailable`; do not infer subscription cost.

## Publication bundle

Publish protocol version, task-manifest hash, base commit, environment lock, candidate configuration hash, seed, plan, raw records, review records, report source, report, and exclusions. Commit or timestamp this bundle before releasing hidden-gate source when safe.

## Invalidation

Do not make a comparative claim if any fixed variable differs, coverage is incomplete, a hidden gate is invalid, raw evidence is missing, or configuration/tasks changed after preregistration. Publish the invalidation reason instead.
