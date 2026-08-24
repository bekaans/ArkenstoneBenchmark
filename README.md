# ArkenstoneBenchmark

A small, auditable framework for evaluating the **same normal coding agent without a project skill** against the **same coding agent with one declared project skill**. It does not claim that a model, agent, or workflow is universally better.

```mermaid
flowchart LR
  A[Task audit] --> B[Preregistered plan]
  B --> C[Isolated paired trials]
  C --> D[Gate + patch evidence]
  D --> E[Blinded review]
  E --> F[Dimension report]
  F --> G[Publish raw evidence]
```

The framework prevents the common false comparison: one workflow receives a different model, version, effort, base prompt, tool profile, base commit, task text, or environment. The workflow/skill profile is the one declared treatment: `normal_agent` receives no project workflow skill and `arkenstone_blueprint` receives only ArkenstoneBlueprint.

ArkenstoneBlueprint is **not enabled by default**. It is a risk-routed delivery workflow for architectural or high-uncertainty work: multi-module changes, public-contract or data-boundary changes, integration-sensitive work, security-sensitive work, and large codebases where diagrams, phase contracts, context capsules, and handoffs prevent plan drift. A small isolated edit is a negative control, not its target use case.

It reports correctness, security, maintainability, plan adherence, stability, duration, retries, tokens, and cost separately. It deliberately emits no composite score or winner.

## Status

The framework is published. The first small-sample, non-conclusive **negative-control** pilot is available in [results/2026-08-24-initial-pilot.md](results/2026-08-24-initial-pilot.md). A representative result must use architectural, multi-file, or integration-sensitive tasks and pass the publication rules in [PROTOCOL.md](PROTOCOL.md).

The actual target experiment is specified in [LIFECYCLE-BENCHMARK.md](LIFECYCLE-BENCHMARK.md): a zero-to-project, multi-phase journey with diagrams, context resets, a late contract change, and final hidden integration/security gates.

## Quick start

Requires Python 3.11+ and no third-party packages.

```bash
cd benchmark
python3 -m unittest discover -s tests -v
python3 fair_benchmark.py plan \
  --manifest tasks.json \
  --base-commit <40-character-commit> \
  --candidate-config candidate-config.template.json \
  --output plan.json
```

The template intentionally fails validation. Copy it, replace every placeholder, and provide SHA-256 digests of the exact prompt and tool profiles. Never store credentials in the candidate configuration.

## What this repository publishes

- a generic, non-production task-manifest schema;
- deterministic, interleaved paired trial planning;
- strict record validation and coverage checks;
- scope/obvious-secret patch checks;
- two-reviewer blinded-review validation; and
- a transparent Markdown report generator.

It does not execute agents, create worktrees, run untrusted task commands, access provider accounts, or contain private task targets or hidden tests.

## Method basis

The protocol follows the reproducibility principles of pinned task instances and explicit test gates described by [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/), the [SWE-bench dataset schema](https://www.swebench.com/SWE-bench/guides/datasets/), and the [AAAI reproducibility checklist](https://aaai.org/conference/aaai/aaai-26/reproducibility-checklist/).

## License

MIT. See [LICENSE](LICENSE).
