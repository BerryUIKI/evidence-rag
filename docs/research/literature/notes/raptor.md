# raptor — "RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval"

**Registry entry:** docs/research/literature/paper_registry.yaml (`id: raptor`)
**Access:** open (ICLR 2024 proceedings)
**Read:** not yet — `review_status: unread`
**Reviewer confidence:** none. Nothing below is from the paper.

> **This note is a skeleton.** It records what the project expects to look for,
> and where SPEC already commits to the paper's role. It contains no mechanism
> claims, because none have been verified. Fill it from the text, per
> `paper_review_template.md`, before any of it is cited.

## Role in this project, as fixed by SPEC

| Where | What SPEC says |
|---|---|
| §6 table | "Hierarchical document retrieval" — relevance: "Local long-document retrieval baseline" |
| §7 | "RAPTOR should also be considered as a local document retrieval comparison" |

That is the whole of the project's current commitment to this paper: it is a
**local** retrieval comparison, not a core benchmark and not a near-neighbour
for the contribution boundary.

## What to establish when reading

- **Evidence representation:** whether RAPTOR maintains anything persistent
  across a session, or builds a static hierarchy offline. These are different
  things and the second would not intersect ESAR at all.
- **Retrieval decisions:** whether the tree structure is queried once or
  traversed adaptively.
- **Stopping:** whether there is any notion of sufficiency.
- **Budget:** whether retrieval cost is bounded.

## Intersection with ESAR — to be written after reading

The likely intersection is *structural representation of a corpus* versus
*structural representation of the evidence acquired in a session*. RAPTOR
preprocesses documents; ESAR accumulates state during a task. If that holds,
the intersection is shallow and the boundary is easy. It must be confirmed, not
assumed.

## Effect on this project

Potentially the `methods/` side if a local-environment comparison is ever built
(SPEC §4.1). Phase 1 does not require it: the two core benchmarks are both
external fixed corpora.
