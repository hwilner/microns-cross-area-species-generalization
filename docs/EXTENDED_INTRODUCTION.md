# Extended Introduction — Paper 3: Does the Rule Travel? Cross-Area and Cross-Species Generalization

![Concept figure: a model trained on mouse primary visual cortex is tested zero-shot, with feature alignment, and with fine-tuning across other cortical areas and the fly visual system, summarized in a generalization matrix](figures/concept_figure.svg)

*Figure 1. The Paper 3 pipeline: train on one wiring diagram (mouse VISp), then move the model to new areas and a new species under three transfer regimes; every cell of the resulting generalization matrix records held-out predictive accuracy, and the off-diagonal shortfalls map where the rule fails.*

> **Builds on:** Paper 1 (`microns-tuning-from-wiring-benchmark` — trained models and benchmark) and Paper 2 (`microns-connectome-gnn-interpretability` — the distilled, interpretable motif features that act as our transferable currency). Paper 4 (`scalable-connectome-gnn-methods`) uses this paper's failure analysis to set its scaling targets. No neuroscience or machine-learning background is assumed — every idea starts from a tiny example on paper.

## Two napkin wiring diagrams

Draw four dots on the left of your page: A, B, C, D, with arrows A → C (3 synapses), B → C (1), C → D (5). This is a tiny connectome — neurons as dots, synapses as numbered arrows. Now draw a *second* napkin on the right: four new dots W, X, Y, Z, with W → Y (3), X → Y (1), Y → Z (5). Different neurons, same *pattern*.

Here is the question of this paper, in napkin form. In Papers 1–2 we trained a model on the left napkin: it learned that "a neuron receiving a strong arrow from a well-connected partner tends to prefer vertical bars" — call that a *rule*. **Does the same rule predict Z's tuning on the right napkin?** If yes, the model learned something general about wiring. If no, it memorized the left napkin.

That is all "generalization" means: a rule you *understand* works in new situations; a rule you *memorized* does not. The everyday version: a student who aces the practice problems but freezes when the exam rewords them had memorized the chapter, not learned the material. This paper gives our models the reworded exam — new cortical areas, and a new species.

## The primer: what the data actually is

**Wiring diagrams as graphs.** Complete or large connectomes now exist at wildly different scales: the 302-neuron worm *C. elegans* [1], the ~139,000-neuron fruit-fly brain [2], and the MICrONS cubic millimeter of mouse visual cortex (>200,000 cells, ~523 million synapses) [3,4]. All are the same kind of object as our napkins: dots and numbered arrows. That shared format is what makes cross-species comparison thinkable at all.

**Function.** MICrONS recorded activity in ~75,000 neurons while the mouse watched visual stimuli [3,4]. In the fly, tuning for well-studied cell types (e.g., T4/T5 motion detectors) comes from decades of literature rather than one co-registered experiment — useful but noisy labels.

**The model.** Paper 1's *graph neural network* is a gossip procedure: each neuron's "note card" of numbers is passed along arrows (weighted by synapse count) and rewritten with learned mixing recipes, over a few rounds, until each card summarizes the neuron's wiring neighborhood and is read out as a tuning prediction [8]. (Friendly background: 3Blue1Brown, https://www.3blue1brown.com/topics/neural-networks.)

**The honest starting point.** Paper 1's coregistered MICrONS subgraph — 12,894 neurons, 8,128 proofread edges (~1.3 arrows per neuron) — produced a *negative* headline: the wiring-aware GNN (R² ≈ 0.04) did not beat a wiring-free feature baseline (R² ≈ 0.06), and shuffling arrows (keeping each neuron's arrow count) changed nothing. **That hangs over everything here**: we are testing the generalization of models whose within-area wiring signal is currently weak, so small transfer effects need extra care.

## The three transfer regimes, on the napkins

"Moving the model to the second napkin" can mean three things, strictest to gentlest:

1. **Zero-shot transfer.** Apply the left-napkin model to the right napkin untouched. No retraining — the exam with no extra study. The purest test of "did it learn a general rule?"
2. **Feature-space alignment.** Keep the model fixed, but *translate* the right napkin into left-napkin language first: relabel both in the shared vocabulary of Paper 2's motif counts and cell-type labels ("converges onto an excitatory neuron", "participates in a feedforward triplet"), so the model sees familiar descriptors. A glossary, not new lessons.
3. **Fine-tuning.** Start from the trained model, then briefly keep training on a few labeled neurons from the new napkin. If a handful of labels restores full accuracy, most of the rule transferred and only details needed adjusting.

```mermaid
flowchart LR
    subgraph Train["Train on source napkin (mouse VISp)"]
        W1[VISp wiring graph] --> G[GNN / motif model]
        L1[VISp tuning labels] --> G
    end
    G --> Z[Zero-shot:<br/>apply untouched<br/>to target]
    G --> A[Alignment:<br/>translate features,<br/>keep model]
    G --> F[Fine-tune:<br/>small labeled budget<br/>on target]
    Z --> T[Target napkins: VISlm/VISal/VISrl<br/>or fly visual system]
    A --> T
    F --> T
```

## The generalization matrix and the transfer gap

The central deliverable is a **generalization matrix**: rows are training distributions (VISp; pooled mouse; fly), columns are evaluation distributions, and each cell holds held-out predictive performance. The diagonal — train and test on the *same* napkin — is the easy case. The off-diagonal is where truth lives.

Scoring uses **R²**: the fraction of variation in tuning the model explains, where 0 means "no better than guessing the average" (Seeing Theory builds this intuition interactively: https://seeing-theory.brown.edu/; StatQuest has short videos: https://statquest.org/video-index/). The key derived quantity:

> **Transfer gap = R²(source → source) − R²(source → target)**
>
> **Plain sentence:** how much accuracy the model loses moving from the napkin it trained on to a new napkin — a small gap means the rule travels; a big gap means it was local knowledge.

```mermaid
flowchart TD
    subgraph Matrix["Generalization matrix (cells = held-out R2)"]
        direction LR
        R1["train: VISp"] --- C1["test VISp<br/>(easy)"] & C2["test VISlm/al/rl"] & C3["test fly"]
        R2["train: pooled mouse"] --- C4["test VISp"] & C5["test other areas"] & C6["test fly"]
        R3["train: fly visual system"] --- C7["test fly"] & C8["test mouse<br/>(hardest)"]
    end
    C2 & C3 & C6 & C8 --> N[Off-diagonal shortfalls<br/>= negative transfer<br/>→ failure taxonomy]
```

## Why cross-species transfer would be a big deal

Mouse and fly visual systems evolved separately for hundreds of millions of years, yet solve overlapping problems — motion, edges, looming objects. In the fly, wiring alone, built into a model, already predicts neural activity across the visual system with striking fidelity [5]. In the mouse, specific wiring rules are documented: excitatory neurons preferentially wire to neurons with similar responses (like-to-like [6]), and inhibitory cell types wire with type-specific patterns [7].

The sharp question: if Paper 2 distills the mouse model into a small set of wiring motifs, and those *same motifs* predict function in the fly, that is evidence for a **universal design principle** — a rule evolution found at least twice. We are careful about limits: no neuron-by-neuron homology exists between fly and mouse, fly labels are noisy literature aggregates, and transfer success is a statement about our models and features, not direct proof of evolutionary conservation. But even a well-mapped *failure* is valuable: if transfer breaks exactly at known anatomical differences (the fly's strict columnar optic lobe vs. the mouse's smoother maps), that localizes which structure–function couplings are species-specific.

## Where this paper sits in the series

```mermaid
flowchart LR
    P1[Paper 1<br/>microns-tuning-from-wiring-benchmark<br/>models, splits, honest null:<br/>GNN 0.04 vs MLP 0.06] --> P3[Paper 3<br/>microns-cross-area-species-generalization<br/>does the rule travel?<br/>THIS REPO]
    P2[Paper 2<br/>microns-connectome-gnn-interpretability<br/>transferable motif features] --> P3
    P3 --> P4[Paper 4<br/>scalable-connectome-gnn-methods<br/>failure analysis defines<br/>scaling fidelity targets]
```

## Key formulas in one sentence each

- **Transfer gap:** R²(source→source) − R²(source→target) — *how much skill is lost moving to a new area or species.*
- **Zero-shot vs fine-tune recovery:** R²(fine-tuned target) − R²(zero-shot target) plotted against labeled-neuron budget — *how much relearning is needed, and how cheap.*
- **Negative transfer:** R²(transfer model) < R²(target-only baseline) — *imported "knowledge" actually hurt, meaning source and target follow different rules.*
- **Feature drift:** distance between the distribution of motif features in source vs. target — *how different the two wiring languages are before we even ask the model anything.* (Background: StatQuest https://statquest.org/video-index/; Seeing Theory https://seeing-theory.brown.edu/; 3Blue1Brown https://www.3blue1brown.com/topics/neural-networks)

## What success looks like

Best case: a generalization matrix whose off-diagonal entries stay high under zero-shot transfer, with Paper 2's motifs as the shared feature language — evidence that function-from-wiring rules are area-general and partly species-general. Equally publishable: a clean map of *where* transfer fails and why, including the honest possibility that Paper 1's weak wiring signal (on the sparse ~1.3-edges-per-neuron graph) means there is currently little rule to transfer — which becomes a concrete requirement for Paper 4's dense-graph methods. The *C. elegans* connectome [1] anchors the structural comparisons as a fully specified reference point.

## References

[1] White et al., *C. elegans* connectome, Phil. Trans. R. Soc. B 314 (1986). DOI: 10.1098/rstb.1986.0056
[2] Dorkenwald et al., FlyWire adult fly brain, Nature 634 (2024). DOI: 10.1038/s41586-024-07558-y
[3] MICrONS Consortium, Functional connectomics spanning multiple areas of mouse visual cortex, Nature 640 (2025). DOI: 10.1038/s41586-025-08790-w
[4] Turner et al., Reconstruction of neocortex, Cell 185 (2022). DOI: 10.1016/j.cell.2022.01.023
[5] Lappalainen et al., Connectome-constrained networks predict fly visual activity, Nature 634 (2024). DOI: 10.1038/s41586-024-07939-3
[6] Ding et al., General wiring rule in mouse visual cortex (like-to-like), Nature 640 (2025). DOI: 10.1038/s41586-025-08840-3
[7] Schneider-Mizell et al., Inhibitory specificity from a connectomic census, Nature 640 (2025). DOI: 10.1038/s41586-024-07780-8
[8] Kipf & Welling, GCN, ICLR 2017. arXiv:1609.02907
[9] Bashivan et al., Neural population control via deep image synthesis, Science 364 (2019). DOI: 10.1126/science.aav9436

*Explainer resources (not citations): StatQuest — https://statquest.org/video-index/ · 3Blue1Brown Neural Networks — https://www.3blue1brown.com/topics/neural-networks · Seeing Theory — https://seeing-theory.brown.edu/*
