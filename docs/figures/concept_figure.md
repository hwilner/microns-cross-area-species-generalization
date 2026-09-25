# Concept figure (Mermaid fallback) — Paper 3: Cross-Area and Cross-Species Generalization

> **Note.** The rendered concept figure is [`01-concept-schematic.png`](01-concept-schematic.png) in this folder — a generated scientific illustration. This file keeps the Mermaid source of the same diagram so it remains editable and re-renderable.

```mermaid
flowchart LR
    T[Train on mouse VISp wiring<br/>Paper 1 GNN + labels] --> Z[Zero-shot:<br/>apply untouched]
    T --> AL[Feature alignment:<br/>shared motif language]
    T --> FT[Fine-tune:<br/>few new labels]
    Z --> M[Generalization matrix<br/>held-out R² per train×test pair]
    AL --> M
    FT --> M
    M --> FL[Fly visual system<br/>FlyWire labels]
    M --> NT[Negative-transfer map:<br/>where the rule fails<br/>→ Paper 4 targets]
    GAP[Transfer gap =<br/>R² source→source − R² source→target] --> M
```
