# Methods — Cross-Area and Cross-Species Generalization

Audience: new contributors. What exists, what is planned, which decisions are open (with the rule that settles them), and the hygiene that keeps transfer claims honest.

## Done

- **Documentation**: `docs/INTRODUCTION.md` (generalization matrix design, data table, references), `docs/EXTENDED_INTRODUCTION.md` (plain-language version) and `docs/RESULTS.md` (the pre-registered results package).
- **Figures**: `docs/figures/01-concept-schematic.svg` (the pipeline) and `docs/figures/02-data-collection.svg` (the data workflow), both rendered deterministically by `tools/render_figures.py` from a committed table of nodes and edges, so a figure cannot drift away from the pipeline it depicts.
- **Repository checks**: `tools/check_docs_consistency.py` verifies the claims these documents make about themselves, and `tools/check_guards.py` proves that each of those checks can fail.
- **Issue tracker**: twenty open issues decompose the work — five umbrella cards (#1, #3, #4, #5) and their fifteen sub-tasks. The full map, with every dependency, is in the README's research plan.
- **Inherited from the companion benchmark** (`microns-tuning-from-wiring-benchmark`): trained GNN and `features_mlp` baseline, fixed splits over the 12,894 coregistered neurons (8,128 edges), the rewired-null procedure, and the evaluation harness — all treated as frozen inputs. **Inherited from the companion interpretability study** (`microns-connectome-gnn-interpretability`): the ablation-validated motif feature set, our planned cross-dataset feature language.

## Intended

| Issue | Work | Depends on |
|---|---|---|
| [#2](../../../issues/2) | Prepare per-area evaluation splits (VISp / VISlm / VISal / VISrl) | benchmark splits |
| [#1](../../../issues/1) | Negative-transfer failure taxonomy | #3 |
| [#5](../../../issues/5) | Run cross-area transfer evaluation | #2, benchmark models |
| [#3](../../../issues/3) | FlyWire cross-species structure–function comparison | #5, companion motif set |
| [#4](../../../issues/4) | Assemble results package and manuscript outline | #1 |

## Planned decisions and rationale

**D1 — The generalization matrix is the single organizing artifact.** Every experiment produces cells of one matrix (train distribution × test distribution × transfer regime). Rationale: it forces symmetric, comparable evaluation and prevents cherry-picking favorable area pairs.

**D2 — Three transfer regimes, always reported together.** Zero-shot, feature-space alignment, and fine-tuning with a labeled-neuron budget sweep (e.g., 16 / 64 / 256 / 1024 labels). Rationale: zero-shot alone overstates failure (maybe only the input format differs); fine-tuning alone overstates success (enough target labels can relearn anything). The *curve* across budgets is the informative object.

**D3 — The companion motif set is the common currency.** Cross-dataset comparisons are run both with raw GNN embeddings and with the companion study's motif-count features. Rationale: motifs are the only representation with a biological name attached; if transfer succeeds on embeddings but fails on motifs (or vice versa) that difference is itself a finding.

**D4 — Fly labels are noisy by construction.** Fly functional labels come from literature cell-type annotations, not co-registered imaging. Rationale for proceeding anyway: typed classes like T4/T5 direction selectivity are among the best-established structure–function links in neuroscience [5]; but we propagate label uncertainty via label-noise-robust losses and a sensitivity analysis (results re-derived under 10–30% random label corruption must not change qualitatively).

## Undecided decisions (with tie-breaking rules)

### U1 — Zero-shot transfer vs. fine-tuning as the headline

- **Option A — Zero-shot headline:** the strongest claim of generality; risk is that trivial input-format mismatches masquerade as biological differences.
- **Option B — Fine-tuning headline:** more practically informative; risk is it conflates "rule transferred" with "rule relearned cheaply."
- **Rule:** neither alone. The headline metric is the **transfer gap at each label budget**, reported as a curve, with zero-shot as the leftmost point. A "general rule" claim requires the zero-shot gap to be small **and** the fine-tune curve to rise above the target-only baseline quickly; if only the second holds, the claim is downgraded to "partially reusable representation."

### U2 — How to test whether source and target use "the same rule"

- **Option A — Performance-based:** the transfer gap and negative-transfer diagnostics (does the transferred model beat a target-only baseline?). Simple, direct, but coarse: two different rules can score similarly.
- **Option B — Representation-based:** compare *how* the model represents neurons in source vs. target (e.g., similarity of learned embedding structure across areas; per-motif attribution agreement from the companion interpretability study). Finer-grained, but representation-similarity measures have their own pathologies.
- **Rule:** both are run; a "same rule" claim requires (i) transfer gap below a pre-registered threshold relative to the rewired-null baseline, and (ii) agreement of the top motif attributions across areas. Disagreement between A and B is reported, not resolved ad hoc.

## Parametric vs. non-parametric decision guide

Typical comparisons: is R² in VISlm significantly lower than in VISp? Does fine-tuning beat target-only training across seeds? With 4 visual areas, a few species settings, and 5–10 seeds, **n is almost always small**.

```mermaid
flowchart TD
    A[Comparing transfer scores] --> B{Paired?<br/>same seeds/splits<br/>across conditions}
    B -->|yes| C{n pairs ≥ 30 and<br/>differences ~normal?}
    B -->|no| D{n large, normal?}
    C -->|yes| E[Paired t-test]
    C -->|no| F[Wilcoxon signed-rank /<br/>paired permutation test]
    D -->|yes| G[Two-sample t-test]
    D -->|no| H[Mann-Whitney U /<br/>permutation test]
    E & F & G & H --> I[Effect size + CI always;<br/>multiple areas → correct for<br/>multiple comparisons]
```

**Rules of thumb.**

1. **Default to non-parametric here.** Our comparison units are seeds × areas — far below n = 30 — so Wilcoxon (paired) or permutation tests are the default. A permutation test needs no distributional assumptions: shuffle labels, recompute, repeat; Seeing Theory (https://seeing-theory.brown.edu/) makes the logic visual.
2. **Pair aggressively.** Same seed, same split, same neuron population evaluated under two regimes — always pair. Pairing removes neuron-to-neuron variance, which dwarfs seed variance in this data.
3. **Multiple comparisons discipline.** The generalization matrix has many cells; any claim drawn from it corrects for the number of cells examined (e.g., Benjamini–Hochberg), and exploratory cells are labeled exploratory.
4. **Effect sizes over p-values.** A 0.005 R² drop can be "significant" with thousands of neurons and meaningless scientifically; report both.

## Hygiene

- **Leakage in graph splits.** The MICrONS graph spans areas, so neurons near an area boundary have cross-area edges. Splits are made **spatially contiguous** (split by region, not by random node draw), and any evaluation neuron whose 2-hop neighborhood crosses into the training region is flagged and reported separately. Random node splits would let the model "cheat" through shared neighbors and inflate transfer scores.
- **Seed policy.** Every cell of the matrix uses ≥ 5 seeds with pinned defaults in `src/`; fine-tuning runs use the same seed set as the source model to keep pairing valid.
- **Null models.** Every transfer score is reported alongside (i) the within-target `features_mlp`-style baseline and (ii) transfer of a model trained on the degree-preserving rewired graph. The companion benchmark's honest null — GNN R² ≈ 0.04 ≈ rewired, below MLP ≈ 0.06 — means the bar for claiming "transfer of wiring knowledge" is beating both, not just beating chance.
- **Honest negative results.** Given the benchmark's sparse-graph negative result, "there is currently little wiring signal to transfer" is a first-class outcome and will be stated as such; it is precisely the input later scaled-up work needs. Negative transfer (transfer *hurts*) is reported, not filtered out.
- **No homology claims.** Fly↔mouse comparisons are framed as shared computational problems, not shared ancestry of circuits; cross-species conclusions are bounded by noisy fly labels and stated as model-level statements only.

## Definition of done for each matrix cell

1. Seed spread (≥ 5 seeds) and paired test vs. baselines reported.
2. Rewired-null transfer score reported alongside.
3. Boundary-leakage flag computed.
4. Label-budget curve (for fine-tune regimes) included.
5. One-sentence plain-language verdict per cell.
