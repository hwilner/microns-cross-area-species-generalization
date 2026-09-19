# Introduction — Paper 3: Cross-Area and Cross-Species Generalization

**Series note:** This is **Paper 3 of 4** in the MICrONS function-from-wiring series. **It builds on Paper 1** (`microns-tuning-from-wiring-benchmark` — models and benchmark) **and Paper 2** (`microns-connectome-gnn-interpretability` — transferable motif feature set). Paper 4 uses this paper's failure analysis to define scaling targets.

## Background

A structure–function relationship found in mouse V1 may be area-specific, cortex-specific, or universal across brains. MICrONS covers multiple visual areas (VISp, VISlm, VISal, VISrl), and FlyWire provides a complete fly brain connectome (139k neurons) with literature-derived functional labels — enabling the first cross-species test of function-from-wiring generalization.

## Research questions

1. Do models trained on VISp transfer to higher visual areas?
2. Which wiring features transfer unchanged across areas and species?
3. Where does negative transfer occur, and why?

## Data

| Resource | Scale | Access |
|---|---|---|
| MICrONS (multi-area) | >200k cells | Open |
| FlyWire (FAFB) | 139k neurons, 54.5M synapses | Open (codex.flywire.ai) |
| Papers 1–2 artifacts | internal | This series |

## Methods

Zero-shot and fine-tuned transfer, feature-level transfer using Paper 2 motifs, cross-species graph alignment, negative-transfer diagnostics.

## Expected contributions

- A generalization matrix for function-from-wiring across areas and species.
- Principled identification of which wiring rules are universal.

## Scope and boundary

Planning, software, and synthetic tests live here. Cross-species functional labels come from published literature and are treated as noisy.
