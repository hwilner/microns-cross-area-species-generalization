# Extended Introduction — Paper 3: Does the Rule Travel? Cross-Area and Cross-Species Generalization

> **Builds on:** Paper 1 (`microns-tuning-from-wiring-benchmark` — trained models and benchmark) and Paper 2 (`microns-connectome-gnn-interpretability` — the distilled, interpretable motif features that act as our transferable currency). Paper 4 (`scalable-connectome-gnn-methods`) uses this paper's failure analysis to set its scaling targets. No neuroscience or machine-learning background is assumed.

## What does it mean to "understand a rule"?

Suppose a student aces every practice problem from one textbook chapter, then freezes on the exam because the questions are worded differently. Did they understand the material? We would say no: they memorized the chapter. **Understanding a rule means being able to apply it in new situations.** In machine learning this ability has a name — *generalization* — and it is the toughest and most meaningful test a model can face.

This paper applies that logic to brain wiring. Paper 1 trained models that predict what a neuron does (its visual tuning) from how it is wired, in one region of mouse visual cortex (primary visual cortex, "VISp"). Paper 3 asks the follow-up: **does a model trained on VISp wiring still work on other visual areas — and on other species entirely?** If yes, the model captured a general rule of cortical organization. If no, it learned something specific to one patch of one mouse's brain — still useful, but a much weaker claim.

## The primer: what the data actually is

**Wiring diagrams as graphs.** Several projects have produced complete or large wiring diagrams (connectomes) of nervous systems, at wildly different scales: the 302-neuron worm *C. elegans* [1], the full ~139,000-neuron brain of the fruit fly [2], and the MICrONS cubic millimeter of mouse visual cortex with >200,000 cells and ~523 million synapses [3,4]. All three are, mathematically, the same kind of object: a graph where nodes are neurons and edges are synapses. That shared format is what makes cross-species comparison thinkable at all.

**Function.** Only some datasets pair wiring with measurements of what neurons do. MICrONS recorded activity in ~75,000 neurons while the mouse watched visual stimuli [3,4]. In the fly, tuning properties for well-studied cell types (e.g., T4/T5 motion-detection neurons) come from decades of literature rather than one co-registered experiment. Paper 1's coregistered MICrONS subset — 12,894 neurons joined by 8,128 proofread edges (~1.3 edges per neuron) — is where its models were trained and honestly evaluated, with a negative headline: the wiring-aware GNN (R² ≈ 0.04) did *not* beat a wiring-free feature baseline (R² ≈ 0.06), and its score was unchanged when edges were randomly rewired while preserving each neuron's connection count. **That negative result hangs over everything in this paper**: we are testing the generalization of models whose within-area wiring signal is weak on the current sparse graph, so small transfer effects must be interpreted with extra care. (For a visual introduction to how these models learn, see the 3Blue1Brown *Neural Networks* series: https://www.3blue1brown.com/topics/neural-networks.)

**Graph neural networks, briefly.** A GNN learns by message passing [8]: each neuron pools information from its wired neighbors, layer by layer, building a summary of its local wiring neighborhood, which is then mapped to a prediction of its tuning. The model's knowledge lives in a set of learned numbers ("weights") that were tuned on VISp data.

## The three transfer regimes

"Transferring" a model to new data can mean three things, from strictest to gentlest:

1. **Zero-shot transfer.** Take the model trained on area A and apply it, untouched, to area B (or to the fly). No retraining. This is the purest test of "did it learn a general rule?" — like taking the exam without any extra study.
2. **Feature-space alignment.** Keep the model mostly fixed, but first translate the new dataset's measurements into the format the model expects — e.g., express both mouse and fly wiring in the shared language of Paper 2's motif counts and cell-type labels. Like giving the student a glossary rather than new lessons.
3. **Fine-tuning.** Start from the trained model but keep training it briefly on a small amount of labeled data from the new area. This tests how much of the knowledge is reusable: if a handful of labeled neurons in area B restores full performance, most of the rule transferred.

```mermaid
flowchart LR
    subgraph Train["Train on source (e.g., mouse VISp)"]
        W1[VISp wiring graph] --> G[GNN / motif model]
        L1[VISp tuning labels] --> G
    end
    G --> Z[Zero-shot:<br/>apply untouched<br/>to target]
    G --> A[Alignment:<br/>translate features,<br/>keep model]
    G --> F[Fine-tune:<br/>small labeled budget<br/>on target]
    Z --> T[Target: VISlm/VISal/VISrl<br/>or fly visual system]
    A --> T
    F --> T
```

## The generalization matrix, and the transfer gap

The central deliverable is a **generalization matrix**: each row is a training distribution (VISp; pooled mouse; fly), each column is an evaluation distribution, and each cell holds held-out predictive performance. The diagonal (train and test in the same area) is the easy case; the off-diagonal is where truth lives.

The key quantity is the **transfer gap**:

> **Transfer gap = R²(source → source) − R²(source → target)**
>
> **Plain sentence:** how much accuracy the model loses when it moves from the data it trained on to new data — a small gap means the rule travels; a big gap means it was local knowledge.

R² itself is just "fraction of the variation in tuning the model explains" — 0 means no better than guessing the average; Seeing Theory (https://seeing-theory.brown.edu/) builds this intuition interactively, and StatQuest (https://statquest.org/video-index/) has short videos on R² and on evaluating models honestly.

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

Mouse and fly visual systems evolved separately for hundreds of millions of years, yet they solve overlapping problems — detecting motion, edges, looming objects. In the fly, wiring alone, built into a model, already predicts neural activity across the visual system with striking fidelity [5]. In the mouse, specific wiring rules are documented: excitatory neurons preferentially wire to neurons with similar responses (like-to-like [6]), and inhibitory cell types wire with type-specific patterns [7].

Now the sharp question: if Paper 2 distills the mouse model into a small set of wiring motifs, and those *same motifs* predict function in the fly, we would have evidence for a **universal design principle** — a rule that evolution arrived at (at least) twice. We are careful about the limits: there is no true neuron-by-neuron homology between fly and mouse circuits, fly functional labels are noisy literature aggregates, and transfer success is a statement about our models and features, not direct proof of evolutionary conservation. But even a well-mapped *failure* is valuable: if transfer breaks exactly at known anatomical differences (e.g., the fly's strict columnar optic lobe vs. the mouse's smoother maps), that localizes which structure–function couplings are species-specific.

## Where this paper sits in the series

```mermaid
flowchart LR
    P1[Paper 1<br/>microns-tuning-from-wiring-benchmark<br/>models, splits, honest null:<br/>GNN 0.04 vs MLP 0.06] --> P3[Paper 3<br/>microns-cross-area-species-generalization<br/>does the rule travel?<br/>THIS REPO]
    P2[Paper 2<br/>microns-connectome-gnn-interpretability<br/>transferable motif features] --> P3
    P3 --> P4[Paper 4<br/>scalable-connectome-gnn-methods<br/>failure analysis defines<br/>scaling fidelity targets]
```

## Key formulas in one sentence each

- **Transfer gap:** R²(source→source) − R²(source→target) — *how much skill is lost when the model moves to a new area or species.*
- **Zero-shot vs fine-tune recovery:** R²(fine-tuned target) − R²(zero-shot target) plotted against labeled-neuron budget — *how much relearning is needed, and how cheap it is.*
- **Negative transfer:** R²(transfer model) < R²(target-only baseline) — *when imported "knowledge" actually hurts, meaning source and target follow different rules.*
- **Feature drift:** distance between the distribution of motif features in source vs. target — *how different the two wiring languages are before we even ask the model anything.* (Background: StatQuest https://statquest.org/video-index/; Seeing Theory https://seeing-theory.brown.edu/; 3Blue1Brown https://www.3blue1brown.com/topics/neural-networks)

## What success looks like

Best case: a generalization matrix whose off-diagonal entries stay high under zero-shot transfer, with Paper 2's motifs as the shared feature language — evidence that function-from-wiring rules are area-general and partly species-general. Equally publishable: a clean map of *where* transfer fails and why, including the honest possibility that Paper 1's weak wiring signal (on the sparse ~1.3 edges/neuron graph) means there is currently little rule to transfer — which becomes a concrete requirement for Paper 4's dense-graph methods. The *C. elegans* connectome [1] anchors the structural comparisons as a fully specified reference point.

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
