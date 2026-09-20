# MICrONS Cross-Area / Cross-Species Generalization (Paper 3)

This independent research repository plans and tracks generalization tests of function-from-wiring models across cortical areas (VISp → VISlm/al/rl) and species (MICrONS mouse vs. FlyWire fly optic lobe). It provides transfer-evaluation utilities for transparent review and extension.

## Series position

This is **Paper 3** of the MICrONS function-from-wiring series (4 papers). **It builds on Papers 1 and 2** (`microns-tuning-from-wiring-benchmark`, `microns-connectome-gnn-interpretability`): trained models, features, and the interpretable motif set are transferred and stress-tested here.

## Research plan

| Planned work | Expected outcome |
|---|---|
| Cross-area transfer within MICrONS | Generalization matrix across visual areas/layers. |
| Feature-level transfer using Paper 2 motifs | Which wiring rules transfer unchanged. |
| FlyWire fly optic-lobe comparison (139k neurons, open) | Cross-species structure–function relationship test. |
| Negative transfer analysis | Where and why prediction fails to transfer. |

**Current status:** planning stage; blocked on Papers 1–2 artifacts.

## What is included

| Path | Contents |
|---|---|
| `src/` | Transfer-learning and cross-species alignment utilities. |
| `tests/` | Synthetic graph tests. |
| `docs/` | Research status, methods scope, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
```

## Keywords

MICrONS, FlyWire, connectomics, transfer learning, cross-species, computational neuroscience, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods for new contributors](docs/METHODS.md)
