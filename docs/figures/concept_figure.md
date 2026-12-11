# Concept figure — Paper 3: Cross-Area and Cross-Species Generalization

**Caption.** The Paper 3 pipeline at a glance: a model is trained on one wiring diagram (mouse VISp), then moved to new areas and a new species under three transfer regimes — zero-shot, feature alignment and fine-tune — and every cell of the generalization matrix records held-out R² for one train-by-test pair. The transfer gap measures how much skill the move costs, and the negative-transfer map is where the rule fails.

```mermaid
flowchart LR
    T["Train on mouse VISp wiring<br/>Paper 1 GNN + labels"]
    Z["Zero-shot:<br/>apply untouched"]
    A["Feature alignment:<br/>shared motif language"]
    F["Fine-tune:<br/>few new labels"]
    M["Generalization matrix<br/>held-out R² per train×test pair"]
    G["Transfer gap =<br/>R²(source→source)<br/>− R²(source→target)"]
    FL["Fly visual system<br/>FlyWire labels"]
    NT["Negative-transfer map:<br/>where the rule fails"]
    T --> Z
    T --> A
    T --> F
    Z --> M
    A --> M
    F --> M
    G --> M
    M --> FL
    M --> NT
```

**Rendered figure:** ![Concept pipeline](01-concept-schematic.svg)

## Where the figure comes from

The rendered figure and the Mermaid source above are both generated from a single table of nodes and edges in `tools/render_figures.py`, so the picture and its editable source cannot drift apart. The renderer uses only the Python standard library and produces the same bytes on every run.

Regenerate the figures after editing a pipeline:

```bash
python tools/render_figures.py
```

Verify that the tracked figures and both Mermaid copies still match that table:

```bash
python tools/render_figures.py --check
```

The check exits non-zero when a tracked figure differs from a fresh rendering, or when the Mermaid source in this file differs from the canonical pipeline. Continuous integration runs it on every push, which is how the repository keeps the rule in `docs/METHODS.md` — "every reported figure must be regenerable end-to-end from committed code" — enforceable rather than aspirational.

The stages the pipeline figure shows are the ones the caption in `docs/INTRODUCTION.md` and `docs/EXTENDED_INTRODUCTION.md` names, and `tools/check_docs_consistency.py` verifies that every stage the caption names appears in the rendered figure and in the figure's alt text.
