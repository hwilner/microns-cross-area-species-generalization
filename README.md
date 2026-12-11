# MICrONS Cross-Area / Cross-Species Generalization (Paper 3)

This independent research repository plans and tracks generalization tests of function-from-wiring models across cortical areas (VISp → VISlm/al/rl) and species (MICrONS mouse vs. FlyWire fly optic lobe). It provides transfer-evaluation utilities for transparent review and extension.

## Introduction

Every connectomics result faces the same skeptical question: is it a general principle, or an accident of one animal, one area, one reconstruction? This repository tests the strongest available answer — **transfer**. A GNN trained on MICrONS VISp that predicts tuning in VISlm without retraining has captured something about cortical organization, not about a particular imaging session; a motif feature set distilled from mouse (Paper 2) that is also predictive in fly would be evidence for a universal design principle. Conversely, mapping *where transfer fails* localizes which aspects of structure–function coupling are area- or species-specific — and negative transfer is reported as a first-class result, not filtered out. The four research questions cover zero-shot cross-area transfer, feature-level transfer of the Paper 2 motif set, negative-transfer localization, and the like-to-like wiring rule in the fly visual system. Full version with data table and references: [docs/INTRODUCTION.md](docs/INTRODUCTION.md).

## Extended introduction

Plain-language walkthrough assuming no background — connectomes as wiring diagrams, graph neural networks as message-passing learners, and why transfer is a stronger test of generality than any single-dataset benchmark: [docs/EXTENDED_INTRODUCTION.md](docs/EXTENDED_INTRODUCTION.md). The pipeline at a glance is in the concept figure ([docs/figures/01-concept-schematic.svg](docs/figures/01-concept-schematic.svg), Mermaid source [docs/figures/concept_figure.md](docs/figures/concept_figure.md)); the data workflow is in [docs/figures/02-data-collection.svg](docs/figures/02-data-collection.svg) ([Mermaid source](docs/figures/data_collection_figure.md)).

**Series position.** This is **Paper 3 of 4** in the MICrONS function-from-wiring series. **It builds on Paper 1** (`microns-tuning-from-wiring-benchmark` — trained models, frozen splits, evaluation harness) **and Paper 2** (`microns-connectome-gnn-interpretability` — ablation-validated motif feature set). Paper 4 uses this paper's failure analysis to define scaling targets.

## Materials and methods

The single organizing artifact is a **generalization matrix**: rows are training distributions, columns are evaluation distributions, and every cell records held-out predictive performance under three transfer regimes — zero-shot, feature-space alignment, and fine-tuning across a label-budget sweep (16 / 64 / 256 / 1024 labels) — always reported together (decisions D1–D2). Paper 2's motif features are the common currency of cross-dataset comparison (D3); fly functional labels are literature-derived and noisy by construction, so label uncertainty is propagated via noise-robust losses and a 10–30 % label-corruption sensitivity analysis (D4). Hygiene rules: spatially contiguous area splits with boundary-leakage flags, ≥ 5 seeds per cell, every transfer score reported beside within-target and rewired-graph null baselines, effect sizes over p-values with multiple-comparison correction across matrix cells, honest negative results, and no fly↔mouse homology claims. Full methods, open decisions (U1–U2 with tie-breaking rules), and the per-cell definition of done: [docs/METHODS.md](docs/METHODS.md).

### Research plan (issue-mapped)

Work is decomposed into 20 atomic issues with explicit dependencies; four `[M]`/`[L]` issues are tracking umbrellas.

| Issue | Work | Depends on |
|---|---|---|
| [#2](../../issues/2) | Prepare per-area evaluation splits (VISp/VISlm/VISal/VISrl) | Paper 1 dataset + harness (external) |
| [#8](../../issues/8) | Pre-register cross-area transfer protocol | #2 |
| [#13](../../issues/13) | Cross-area evaluation harness with unit tests (`src/transfer.py`) | #8 |
| [#15](../../issues/15) | Run zero-shot + fine-tuned cross-area transfer with baselines | #13 |
| [#18](../../issues/18) | Versioned generalization matrix and summary | #15 |
| [#5](../../issues/5) | Umbrella: cross-area transfer evaluation | #2; sub-tasks #8, #13, #15, #18 |
| [#7](../../issues/7) | Build FlyWire optic-lobe graph with cited functional labels | #5; Paper 2 motif set (external) |
| [#11](../../issues/11) | Apply Paper 2 motif feature set to FlyWire graph | #7; Paper 2 motif set (external) |
| [#17](../../issues/17) | Cross-species structure–function comparison with nulls | #11 |
| [#19](../../issues/19) | FlyWire cross-species comparison report | #17 |
| [#3](../../issues/3) | Umbrella: FlyWire cross-species comparison | #5; sub-tasks #7, #11, #17, #19 |
| [#6](../../issues/6) | Pre-register negative-transfer failure taxonomy categories | #3 (gates #10) |
| [#10](../../issues/10) | Failure breakdown by area, species, and feature | #6; transfer results (#5) |
| [#14](../../issues/14) | Failure taxonomy report as first-class results | #10 |
| [#1](../../issues/1) | Umbrella: negative-transfer failure taxonomy | #3; sub-tasks #6, #10, #14 |
| [#9](../../issues/9) | Figure scripts for results package | #1 |
| [#12](../../issues/12) | Results tables for results package | #1 |
| [#16](../../issues/16) | Reproducibility re-run of results | #9, #12 |
| [#20](../../issues/20) | Draft manuscript outline | #1 |
| [#4](../../issues/4) | Umbrella: results package + manuscript outline | #1; sub-tasks #9, #12, #16, #20 |

## Results

**Current status:** planning stage; blocked on Papers 1–2 artifacts. No empirical results exist yet. The results package is pre-registered in [docs/RESULTS.md](docs/RESULTS.md): captioned paper-style Tables 1–5 (split inventory, zero-shot generalization matrix, label-budget curves, cross-species comparison, failure taxonomy) and planned Figures 1–2, each linked to its authorizing issue(s), plus a completed validation record (Table 6). Given Paper 1's sparse-graph negative result, "there is currently little wiring signal to transfer" is a first-class outcome and will be stated as such if that is what the matrix shows. The software verification record for this repository is [docs/VERIFICATION.md](docs/VERIFICATION.md); it reports what the checks above established and, equally, what they did not.

## What is included

| Path | Contents |
|---|---|
| `docs/` | Introduction, extended introduction, methods, pre-registered results skeleton, concept figure and data-workflow figure. |
| `src/` | *Planned* — transfer-learning and cross-species alignment utilities (arrive with [#13](../../issues/13)). |
| `tests/` | *Planned* — synthetic graph tests, including a two-"area" toy graph with a planted wiring rule (arrive with [#13](../../issues/13)). |
| `tools/` | Figure renderer, repository checks, and the mutation harness that proves those checks can fail. |

## Use and validation

```bash
python -m pytest -q   # planned entry point; the harness + synthetic tests land with issue #13
```

There is no analysis code in the current tree: `src/` and `tests/` are the implementation deliverables of issue #13, so there is no synthetic test suite for model behaviour to run, and `python -m pytest -q` becomes valid when [#13](../../issues/13) closes. What *is* executable today is the repository's own documentation tooling, which checks the claims these documents make about themselves; continuous integration runs it on every push.

The runs behind that tooling are recorded in [docs/VERIFICATION.md](docs/VERIFICATION.md). Real-data runs are deferred (need Papers 1–2 artifacts, MICrONS per-area splits, and FlyWire access).

## Keywords

MICrONS, FlyWire, connectomics, transfer learning, cross-species, computational neuroscience, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods for new contributors](docs/METHODS.md)
- [Pre-registered results skeleton](docs/RESULTS.md)
