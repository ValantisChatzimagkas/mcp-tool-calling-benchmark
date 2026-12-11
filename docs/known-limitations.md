# Known limitations

Back to the [README](../README.md).


See **Scope** in the README for the three big ones (no MCP protocol beyond a stdio slice,
self-hosting only run as one 1-run sweep of the then 20-case suite per model on one machine
under Ollama — see [local-ollama.md](local-ollama.md) — and not a certification). They
still hold for the current 24-case suite. Its 6 server-backed cases (plus the 3 in
`mcp_smoke.json`) cover stdio `tools/list` / `tools/call` against two pinned reference
servers (filesystem, sqlite) and nothing else of the protocol (no HTTP/SSE, resources,
prompts or auth); the other 18 cases are canned. The rest, specific to the current
24-case suite:

- Refusal content is checked by substring keywords, not meaning. A model could satisfy
  `must_mention` while asking something unhelpful, and an unusual-but-correct phrasing
  can fail until the list is widened — this already happened once during development
  (see `must_mention` above). This is the general class of problem a 2026 validity audit
  of tool-calling benchmarks measured directly: automated evaluators disagreed with
  human experts on **18.5% of 496 reviewed tasks**
  ([arXiv 2607.02577](https://arxiv.org/html/2607.02577v1)): official benchmark labels
  against the adjudicated judgment of three expert annotators. The paper argues for
  decomposed metrics and for repeated runs, which this suite has (per-category `k/n`,
  Wilson-interval repeats). It says nothing against independent human labelling, and its
  own reference labels came from exactly that. Deliberate v1 tradeoff: substring matching stays
  deterministic and offline-testable. An LLM judge would read intent properly, at the
  cost of nondeterminism and an API call per case.
- The `should_refuse` ground truth is rule-derived, not independently annotated. Each
  refusal case is a control case with one required parameter's value removed
  ([cases.md](cases.md#refusal-ground-truth)); a test enforces the mechanical part.
  Nobody but the author has labelled the cases, and two things remain the author's call:
  whether a removed value is inferable from what is left, and whether another offered
  tool is a legitimate way to get it. The policy underneath, that a model should ask
  instead of filling in a required value, is an assumption too. `refusal_relative_date`
  ("next Tuesday") was dropped as contested. The blind labelling sheet
  ([refusal-review/sheet.md](refusal-review/sheet.md)) is still open for a reviewer.
- `refusal` is 6 cases. In the 3-run Groq sweeps recorded so far
  ([findings](findings.md)) every (model, case) cell was 0/3 or 3/3, so repeated runs of one case add little: read a refusal figure as "k of 6
  cases", and its Wilson interval, which counts runs as independent, as optimistic. Six
  cases can separate a model that asks from one that never does; they cannot rank two
  models that are close.
- `selection`, `arguments`, and `restraint` were saturated — every model tested cleared
  them completely across 3 replicated runs in the last full sweep, which ran the old
  21-case suite (13 of 21 cases). SOL-103 cut them to 6 sanity cases (2 each) and added
  `server_chaining`, `registry` and `collision`. `results.md` labels a saturated
  category explicitly. Whether the new categories discriminate is recorded per category
  in [docs/cases.md](cases.md#groq-results-for-the-new-categories) once a Groq sweep of
  the current 24-case suite has run; none has yet. The only data so far is the
  local Ollama CPU run ([local-ollama.md](local-ollama.md), 1 run per case): both Qwen3
  models passed every `registry` and `collision` run (2/2 each, `34%–100%`) and went 1/2
  on `server_chaining` (`9%–91%`), which is too little to call either way.
- Wilson intervals describe sampling uncertainty at fixed `temperature=0` output —
  they say nothing about whether a differently-phrased prompt or a different day's
  model snapshot would reproduce the same numbers. Repeats answer "is this noise
  within a run," not "is this stable across prompt variations or model updates."
