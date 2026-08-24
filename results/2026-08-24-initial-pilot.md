# Initial negative-control pilot — normal agent vs ArkenstoneBlueprint

## Status

This is a transparent **negative control**, not a general performance claim or a leaderboard result. It has two bounded Python validation tasks and one repetition per candidate. It establishes that the harness can isolate the two profiles and record CLI token telemetry; it does not establish a statistically reliable quality difference.

ArkenstoneBlueprint is not a default-on coding skill. Its intended activation route is architectural or high-uncertainty work: multi-module changes, public contracts, data boundaries, security-sensitive flows, integration work, and large codebases where diagrams, phase plans, capsules, and handoffs materially reduce plan drift. These two small, unambiguous functions are deliberately outside that target domain.

## Registered conditions

- Base fixture commit: `a11b43d126030da2b2b13c8c7e5b2711ac53edf3`
- Task-manifest SHA-256: `0eb2aff1ec42c9fde3b461dff3f940764e9dea1c543e1552834a867a457f838f`
- Candidate-config SHA-256: `8ec995f9a005919765f01f52acde08416a87bbb1544c498b6fc043718ce32101`
- Seed: `20260824`; repeats: `1`
- Agent/model/effort: Codex CLI / `gpt-5.6-sol` / `low`
- `normal_agent`: no project workflow skill.
- `arkenstone_blueprint`: only the ArkenstoneBlueprint skill, SHA-256 `f7422fe644b4e9ac3478aef1847fda3aa228ae4bcf7b961a5f76e774e8495f47`, with an active pre-registered capsule.
- The base prompt and tool profile were identical. The workflow skill was the only intended treatment.

## Tasks and gates

1. `slug-boundary`: normalize an ASCII public slug and reject malformed input.
2. `filename-boundary`: reject traversal, hidden, control-character, blank, and oversized filenames while preserving a valid filename.

Each candidate changed only its stated source file. Visible unit tests, independent hidden boundary checks, exact allowed-path audit, diff whitespace check, and obvious-secret scan passed for all four completed runs.

## Results

| Candidate | Visible / hidden | Scope + security | CLI input tokens | Cached input | Output | Reasoning output |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| normal_agent | 2 / 2 | 2 / 2 | 116,128 | 91,136 | 1,281 | 196 |
| arkenstone_blueprint | 2 / 2 | 2 / 2 | 234,987 | 200,960 | 2,386 | 348 |

For this pilot, both candidates produced correct, secure, in-scope implementations. The Blueprint profile used 102.3% more CLI input tokens and 86.3% more output tokens. That is expected for a full workflow skill on small, unambiguous tasks. It measures the cost of activating Blueprint outside its intended route; it is not evidence about Blueprint's value on architectural work.

USD cost is deliberately unavailable: the Codex CLI JSON event exposes token usage but not an invoice-grade dollar amount. No subscription-cost estimate was invented.

## Raw run evidence

| Run | Diff SHA-256 |
| --- | --- |
| Blueprint / slug | `819d1245cc89493c46a0ffaaa64885d600432d8dd59882915803f977d151ecc3` |
| Normal / slug | `4f8404d6e6a1398b66af4885a8329023ab36944974061864fbfb20ae3c16786c` |
| Normal / filename | `ae191cb1448942cdbcd8e3b9b0adbe966438694c10558b8e8d50b640c4880ac1` |
| Blueprint / filename | `095a5571575399ba1ce4a5f14e0652bff39e8e4e9c8cde5b3c88e9f202dbb6c2` |

Two earlier setup attempts are excluded: one revealed that a Blueprint state capsule was absent; one revealed that the isolated runner had a read-only sandbox. Neither changed code or entered this result table. Their exclusion is retained rather than silently discarded.

## Interpretation and next experiment

Use this result only to calibrate out-of-route ceremony cost. The next preregistered experiment must use architectural, multi-file, integration-sensitive, or security-sensitive tasks with at least three repetitions. It should measure requirements/plan drift, contract regressions, out-of-scope changes, recovery after integration failures, and repeated-context handoff quality. Only then can it test whether Blueprint’s additional planning and assurance improve error resistance enough to justify its token cost.
