# ADR-004 — Thin client with a content-addressed response cache

**Status:** Accepted
**Date:** 2026-11-30
**Decides:** A-04
**Forecloses:** an unkeyed cache; a provider-abstraction layer

## Context

The cost model in `review.md`: $34 for the Week 2 calibration, $67 for the pilot,
$724 for the full run, $2,171 with three repeats on agent conditions. These are
not large. What they do not include is the cost of a run that fails at 80% and
must be redone, or of a prompt fix that invalidates every prior result.

Criterion 1 from the register was the sharp one: *does caching threaten
reproducibility — can a cached response from a different model version silently
violate C-1?*

## Decision

**A thin wrapper over the Anthropic SDK, with a content-addressed cache and no
provider abstraction.**

### The cache key

```
cache_key = sha256(
    model_version || "\x00" ||
    prompt_sha256 || "\x00" ||
    canonical_json(params) || "\x00" ||
    canonical_json(tool_set)
)
```

`model_version` is the **concrete dated id** from the config
(`claude-opus-5-5`, never an alias), and it is in the key. That is what closes
criterion 1: a cache hit implies the same model version produced it, so a cached
response cannot come from a different one.

`tool_set` is in the key because the system prompt and tool definitions render
before messages in the cache prefix; a changed tool set changes the request even
if the prompt is identical.

### Where responses live

One SQLite table, `response_cache(key TEXT PRIMARY KEY, response_json TEXT,
created_at TEXT, model_version TEXT, input_tokens INT, output_tokens INT)`.
Same database as the document store (ADR-003) — one file to back up, one file to
move between machines.

### Defaults

| Setting | Default | Why |
|---|---|---|
| Model | `claude-opus-5-5` | Current Opus; $4/$20 per MTok |
| `output_config.effort` | **set explicitly to `medium`** | On Opus 5.5 the default is `medium` but it can drift; stating it makes the run reproducible |
| `thinking` | omitted (adaptive) | Cannot be disabled on Opus 5.5 — `{type:"disabled"}` returns 400 |
| `temperature` | not sent | Sampling params are rejected on Opus 5.5; determinism comes from the cache and from repeats (ADR-010), not from temperature |
| Cache | **on** | It is the difference between a retry costing $0 and costing $67 |
| Cache misses logged | yes | A run with an unexpected miss rate has a non-determinism bug |

### Cache and reproducibility, stated honestly

A cache makes a **re-run** reproducible. It does not make the **original**
generation reproducible — two independent runs at the same settings will differ.
That distinction is why ADR-010 adopts repeats for agent conditions, and why
`execution.deterministic` exists as a per-condition field that must be `false` for
anything containing an LLM call.

A cache is therefore a **cost** mechanism and a **debugging** mechanism, and it
must not be reported as a determinism claim. The config field
`execution.deterministic: false` remains correct for B9/B10/B11 even with a warm
cache.

## Why not a provider abstraction

The project uses one provider for the research runs. A `LLMProvider` interface
would be an abstraction over a set of one, and SPEC §7.1 requires the *same*
model across compared conditions — the opposite of provider diversity. The judge
is a different model (see ADR-007) and gets its own client, not a second
implementation of an abstraction designed for one.

**Self-RAG is the exception worth noting.** SPEC §7 requires its model
differences to be documented rather than presented as a fair comparison. If it
needs a locally hosted model, that is a separate code path, and it is exactly one
condition. It does not justify an abstraction layer.

## Consequences

**Positive.** A failed run resumes at near-zero model cost (ADR-008). A prompt
revision invalidates exactly the affected entries instead of everything.

**Negative.** The cache grows. At ~12K input + 400 output tokens per entry and
~40K condition-queries, expect a few GB of JSON. Acceptable on 168 GB free.

**Negative.** A cache keyed on `params` means an unrecorded parameter change is a
cache miss, not a silent corruption — which is the safe direction, but it also
means the cache cannot tell you *what* changed. That is what the provenance block
in `per_query_result.json` is for.

**Foreclosed.** Prompt-prefix caching as an optimisation is *not* foreclosed — it
is orthogonal and should be enabled, since the system prompt and tool definitions
are stable across queries and render before the messages. It is a per-request
`cache_control` placement, not a change to this ADR's design.
