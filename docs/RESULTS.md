# Results — Cross-Area and Cross-Species Generalization

**Status:** planning stage. The repository currently contains planning documents only (`docs/`); no empirical results exist yet. All analysis work is gated on the issue dependency chain — per-area splits ([#2](../../../issues/2)) → transfer protocol pre-registration ([#8](../../../issues/8)) → evaluation harness ([#13](../../../issues/13)) → transfer runs ([#15](../../../issues/15)) → versioned matrix ([#18](../../../issues/18)) — and on frozen artifacts from the companion repositories (`microns-tuning-from-wiring-benchmark`, `microns-connectome-gnn-interpretability`).

This file pre-registers the results package structure: every table and figure below is a captioned, paper-style placeholder linked to the issue(s) that authorize filling it. Cells stay empty until the authorizing issues close; filling a cell from an unauthorized analysis is out of scope by design.

## Planned tables

**Table 1. Per-area evaluation split inventory.** MICrONS neurons per visual area (VISp, VISlm, VISal, VISrl) with tuning-label availability, QC thresholds (identical to the companion benchmark), and versioned manifest identifiers. Splits are spatially contiguous by area; evaluation neurons whose 2-hop neighborhood crosses into a training region are flagged and counted separately.
*Authorized by:* [#2](../../../issues/2) (blocked by the companion benchmark's dataset/harness, external).

| Area | Neurons | With tuning labels | QC thresholds | Boundary-leakage flags | Manifest version |
|---|---|---|---|---|---|
| VISp | — | — | — | — | — |
| VISlm | — | — | — | — | — |
| VISal | — | — | — | — | — |
| VISrl | — | — | — | — | — |

**Table 2. Zero-shot cross-area generalization matrix.** The single organizing artifact (decision D1): held-out R² (mean ± SD over ≥ 5 seeds) for each train × test area pair, reported alongside (i) the within-target `features_mlp`-style baseline and (ii) transfer of a model trained on the degree-preserving rewired graph. A "transfer of wiring knowledge" claim requires beating both, per the benchmark's honest-null calibration. One-sentence plain-language verdict per cell (METHODS definition of done).
*Authorized by:* [#8](../../../issues/8) (protocol pre-registration), [#13](../../../issues/13) (harness), [#15](../../../issues/15) (runs), versioned in [#18](../../../issues/18); umbrella [#5](../../../issues/5).

| Train ↓ / Test → | VISp | VISlm | VISal | VISrl |
|---|---|---|---|---|
| VISp | — | — | — | — |
| VISlm | — | — | — | — |
| VISal | — | — | — | — |
| VISrl | — | — | — | — |

**Table 3. Fine-tuning label-budget transfer curves.** Transfer gap vs. the target-only baseline at label budgets 16 / 64 / 256 / 1024 per area pair, with zero-shot as the leftmost point. Headline metric per undecided-decision rule U1: a "general rule" claim requires a small zero-shot gap **and** a fine-tune curve that rises above target-only quickly; otherwise the claim is downgraded to "partially reusable representation."
*Authorized by:* [#15](../../../issues/15) → [#18](../../../issues/18); umbrella [#5](../../../issues/5).

| Train → Test | 0 (zero-shot) | 16 labels | 64 labels | 256 labels | 1024 labels | Target-only ceiling |
|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — |

**Table 4. Cross-species structure–function comparison (mouse → fly).** Per-relationship hold/fail verdicts for the companion motif-based structure–function relationships evaluated on the FlyWire optic-lobe feature tables, with null baselines, uncertainty, and explicit label-noise sensitivity (results re-derived under 10–30 % random label corruption must not change qualitatively; decision D4). Framed as shared computational problems, not circuit homology (METHODS hygiene).
*Authorized by:* [#7](../../../issues/7) (FlyWire graph + cited labels), [#11](../../../issues/11) (motif features on FlyWire), [#17](../../../issues/17) (comparison with nulls), reported in [#19](../../../issues/19); umbrella [#3](../../../issues/3).

| Structure–function relationship | Holds in fly? | Effect + CI | Null comparison | Label-noise sensitivity (10–30 %) |
|---|---|---|---|---|
| — | — | — | — | — |

**Table 5. Negative-transfer failure taxonomy.** Pre-registered failure categories with counts broken down by area, species, and feature, plus representative exemplars. Failures are first-class results — negative transfer (transfer *hurts*) is reported, not filtered out, and "little wiring signal to transfer" is a first-class outcome given the benchmark's sparse-graph negative result.
*Authorized by:* [#6](../../../issues/6) (pre-registered categories), [#10](../../../issues/10) (breakdown), [#14](../../../issues/14) (report); umbrella [#1](../../../issues/1).

| Failure category (pre-registered) | Definition | Count (area) | Count (species) | Count (feature) | Exemplar |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

## Planned figures

**Figure 1. Generalization matrix heatmap with label-budget curves.** Heatmap of Table 2 cells with per-cell verdicts; inset fine-tuning curves from Table 3.
*Authorized by:* [#9](../../../issues/9) (figure scripts, deterministic regeneration); data from [#18](../../../issues/18).

**Figure 2. Cross-species comparison and failure taxonomy summary.** Hold/fail panel from Table 4 with label-noise sensitivity bands; failure-category panel from Table 5.
*Authorized by:* [#9](../../../issues/9); data from [#17](../../../issues/17)/[#19](../../../issues/19) and [#10](../../../issues/10)/[#14](../../../issues/14).

Results-package assembly (versioned tables + figures) is tracked in [#12](../../../issues/12), the manuscript outline in [#20](../../../issues/20), and the reproducibility re-run in [#16](../../../issues/16); all under umbrella [#4](../../../issues/4).

## Validation record

**Table 6. Repository validation record (2026-10-29 run).** Audit and infrastructure validation performed on the current `main` branch; no empirical analysis was run or authorized.

| Check | Result | Notes |
|---|---|---|
| Documentation links (README ↔ `docs/`) | PASS | `INTRODUCTION.md`, `EXTENDED_INTRODUCTION.md`, `METHODS.md` all present and linked; concept figure present (`docs/figures/01-concept-schematic.png`). |
| Issue graph integrity | PASS | 20/20 issues open; dependency chains verified: #2 → #8 → #13 → #15 → #18 (umbrella #5); #7 → #11 → #17 → #19 (umbrella #3, blocked by #5 + the companion motif set); #6/#10/#14 (umbrella #1, blocked by #3); #9 ← #1, #12/#16/#20 (umbrella #4, blocked by #1). |
| Test suite (`python -m pytest -q`) | DEFERRED (needs code) | `src/` and `tests/` are planned paths not yet committed; the harness and its synthetic unit tests arrive with [#13](../../../issues/13). README "Use and validation" updated to say so. |
| Real-data compute (transfer runs, FlyWire comparison) | DEFERRED (needs environment/data) | Gated on the companion repositories' frozen artifacts, MICrONS per-area splits (#2), and FlyWire access (#7). |

## Software verification record — 2026-12-11

This section records what was **executed** against the committed tree on
2026-12-11. It is a record about this repository's own software and
documentation, not about neuroscience, and it **establishes no scientific
result**. Tables 1–5 and the figure register above are unchanged and remain
empty, and the dated validation record of 2026-10-29 above is left exactly as
it was, including its reference to the PNG asset that was tracked then: the
concept figure is now `docs/figures/01-concept-schematic.svg`, and the
PNG it named was removed by this sweep.

| Check | Criterion | Verdict |
|---|---|---|
| Documentation claims (`python tools/check_docs_consistency.py`) | relative links resolve; relative issue links climb to this repository's issue tracker; no document claims a reserved table or figure number; the quoted benchmark numbers agree with each other; the worked examples are self-consistent | PASS |
| Figure rendering (`python tools/render_figures.py --check`) | both tracked figures are byte-identical to a fresh rendering, and both Mermaid sources match the committed node and edge tables | PASS |
| Mutation harness (`python tools/check_guards.py`) | every check is proved able to fail: 13 of 13 mutations applied and caught, plus three network-free proofs (a check that could not run is reported as a skip rather than a pass, the checker survives an absent local certificate authority, and the transport falls back to the next trust store) | PASS |
| Live issue map (`python tools/check_docs_consistency.py --only issue-map --require`) | every issue the documentation cites exists in this repository; `--require` makes the command fail when the check could not run | PASS |
| Continuous integration on the first merge commit (`b343ff3`) | all three workflow jobs pass on a runner that has no local certificate authority | FAIL — the issue-map job aborted because the checker demanded a certificate-authority file that exists only on the development machine; fixed in the branch that carries this section, and guarded by the three proofs listed above |
| Real-data compute (transfer runs, FlyWire comparison) | — | DEFERRED (needs environment/data — the companion repositories' frozen artifacts, per-area splits #2, and FlyWire access #7) |

The full record, including what this run does **not** establish, is in
[docs/VERIFICATION.md](VERIFICATION.md).
