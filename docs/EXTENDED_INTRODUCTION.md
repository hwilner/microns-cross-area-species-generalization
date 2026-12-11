# Extended Introduction — Paper 3: Does the Rule Travel? Cross-Area and Cross-Species Generalization

![Concept figure: a model trained on mouse VISp wiring is moved to new cortical areas and to the fly visual system under three transfer regimes — zero-shot, feature alignment and fine-tune — with every cell of the generalization matrix recording held-out R-squared, a transfer gap measuring the skill lost in the move, and a negative-transfer map marking where the rule fails](figures/01-concept-schematic.svg)

*Concept figure. The Paper 3 pipeline: train on one wiring diagram (mouse VISp wiring), then move the model to new cortical areas and to the fly visual system under three transfer regimes — zero-shot, feature alignment, fine-tune; every cell of the resulting generalization matrix records held-out R² per train×test pair, the transfer gap measures how much skill the move costs, and the negative-transfer map shows where the rule fails. (Mermaid source: `figures/concept_figure.md`.)*

> **Builds on:** Paper 1 (`microns-tuning-from-wiring-benchmark` — trained models and benchmark) and Paper 2 (`microns-connectome-gnn-interpretability` — the distilled, interpretable motif features that act as our transferable currency). Paper 4 (`scalable-connectome-gnn-methods`) uses this paper's failure analysis to set its scaling targets. No neuroscience or machine-learning background is assumed — every idea starts from a tiny example on paper.

![Data workflow figure: the volumetric EM volume of mouse visual cortex and the measured function data become the mouse wiring graph, while the FlyWire whole-brain connectome and its noisy literature cell-type labels become the fly wiring graph, and both are written in a shared feature format as comparable graph datasets](figures/02-data-collection.svg)

*Data workflow. The volumetric EM volume of mouse visual cortex and the measured function data become the mouse wiring graph; the FlyWire whole-brain connectome and its noisy literature cell-type labels become the fly wiring graph; both are written in a shared feature format, so the two datasets are comparable graph datasets for transfer evaluation. (Mermaid source: `figures/data_collection_figure.md`.)*

## Start here: the math toolkit from zero

Every symbol used later in this document is defined here in plain words, with a tiny numeric example. Nothing below assumes any math background. Come back whenever a symbol looks unfamiliar.

- **Vector.** A short list of numbers in fixed order, like $`(3, 1)`$ — e.g. a neuron's motif counts "3 convergence motifs, 1 triplet". Two neurons are comparable when their vectors line up.
- **Matrix.** A table of numbers with rows and columns. The *generalization matrix* at the heart of this paper is literally one: rows = where the model trained, columns = where it was tested, each cell an R² score like $`0.22`$.
- **Sum (Σ).** $`\sum`$ means "add these up": $`\sum_j w_j`$ over $`(3, 1, 5)`$ is $`9`$. A **weighted sum** multiplies first: $`3 \cdot 1 + 1 \cdot 1 = 4`$.
- **Probability (as a fraction).** A count over a total, between 0 and 1: 9 successes in 20 neurons is $`9/20 = 0.45`$. Most "probabilities" in this paper are exactly such hit rates.
- **Expectation (average).** $`\mathbb{E}[x]`$ or $`\bar{x}`$ is the ordinary average: add up, divide by the count. *Example:* average of $`(0.5, 0.1, 0.3, 0.9)`$ is $`0.45`$.
- **Log₂ and bits.** $`\log_2(n)`$ = "yes/no questions to pin down one of $`n`$ options": $`\log_2(8) = 3`$. Entropy, $`H = -\sum_i p_i \log_2 p_i`$, is the average number of questions a random quantity carries; a fair coin carries 1 bit.
- **Graph.** $`G = (V, E)`$: nodes $`V`$ and weighted arrows $`E`$. *Example:* $`V = \{A,B,C,D\}`$, $`E = \{A\to C (3), B\to C (1), C\to D (5)\}`$ — the left napkin of this paper.
- **Dot product.** Multiply two vectors position by position and add: $`(3,1) \cdot (2,4) = 6 + 4 = 10`$. It measures how aligned two feature lists are.
- **Cosine similarity.** $`\cos\theta = \frac{u \cdot v}{\lVert u \rVert \, \lVert v \rVert}`$, from −1 (opposite) to +1 (same direction), ignoring overall size. *Example:* $`u = (3,1)`$, $`v = (3,4)`$: $`\cos\theta = 13 / (\sqrt{10}\cdot 5) \approx 0.82`$ — mostly aligned, but not perfectly.
- **R² (coefficient of determination).** $`R^2 = 1 - \frac{\text{model's squared errors}}{\text{squared errors of guessing the average}}`$; 0 means "no better than the average", and negative means worse than lazy. *Example:* errors 0.03 vs. 0.35 give $`R^2 \approx 0.91`$.
- **Distance between point clouds (feature drift).** One simple version: the distance between the two cloud centers, $`\lVert \mu_P - \mu_Q \rVert`$. *Example:* centers $`(3,1)`$ and $`(3,4)`$ are $`\sqrt{0^2 + 3^2} = 3`$ apart.

## Two napkin wiring diagrams

Draw four dots on the left of your page: A, B, C, D, with arrows A → C (3 synapses), B → C (1), C → D (5). This is a tiny connectome — neurons as dots, synapses as numbered arrows. Now draw a *second* napkin on the right: four new dots W, X, Y, Z, with W → Y (3), X → Y (1), Y → Z (5). Different neurons, same *pattern*.

Here is the question of this paper, in napkin form. In Papers 1–2 we trained a model on the left napkin: it learned that "a neuron receiving a strong arrow from a well-connected partner tends to prefer vertical bars" — call that a *rule*. **Does the same rule predict Z's tuning on the right napkin?** If yes, the model learned something general about wiring. If no, it memorized the left napkin.

That is all "generalization" means: a rule you *understand* works in new situations; a rule you *memorized* does not. The everyday version: a student who aces the practice problems but freezes when the exam rewords them had memorized the chapter, not learned the material. This paper gives our models the reworded exam — new cortical areas, and a new species.

### The many roads to generalization

**Road 1: set theory (memorization as lookup, rule as compression).** A memorizing model is a lookup table: a set of (neuron, answer) pairs covering exactly the training neurons. A *rule* is a shorter description that also covers neurons outside the set. *Worked example:* napkin truths are A: 0.5, B: 0.1, C: 0.3, D: 0.9. A lookup table storing 4 pairs "predicts" all 4 training neurons perfectly and says nothing about a fifth neuron E. A rule like "prediction = 0.2 × (number of strong incoming arrows)" uses one line: A has 0 strong inputs → 0.0 (error 0.5), ... it fits worse on the training set but is *defined* for any E that arrives. Generalization = the rule's errors on the complement set {neurons not seen in training}. *What this road buys you:* memorization versus understanding becomes a question about the size of the description, not the size of the score. *What it costs you:* "shorter description" is informal here; turning it into bits requires the counting road below.

**Road 2: probability as frequencies (the reworded exam as a count table).** Take the trained model to the second napkin and simply count hits. *Worked example:* on the left napkin (trained), the model is within tolerance on 18 of 20 neurons; on the right napkin (new area), 9 of 20. The 2×2-style summary — source 18/20, target 9/20 — *is* the generalization claim; the transfer gap in hit rate is 0.90 − 0.45 = 0.45. No curves, no distributions: just two fractions and their difference. *What this road buys you:* the headline result of the whole paper is a subtraction of two fractions that anyone can recompute from the released predictions. *What it costs you:* fractions hide *which* neurons failed; 9/20 could be uniform mediocrity or 9 neurons perfect and 11 disastrous, and the difference matters for the failure taxonomy.

**Road 3: geometry (transfer as distance between point clouds).** Plot each neuron's features (motif counts, cell type) as a point; the source area is one cloud of points, the target area another. *Worked example:* suppose source neurons cluster around (3, 1) — 3 convergence motifs, 1 triplet — and target neurons cluster around (3, 4). The clouds overlap in the convergence coordinate but are 3 apart in the triplet coordinate. A rule depending only on the first coordinate transfers; a rule leaning on triplets breaks, and you can *see* why from the plot before running anything. "Feature drift" in the formulas section is exactly this distance, formalized. *What this road buys you:* transfer failure becomes a visible gap between two clouds, attributable to specific coordinates (motifs). *What it costs you:* real feature vectors have dozens of coordinates; the 2D picture is a shadow of a high-dimensional object, and shadows can make separated clouds look overlapping.

## The primer: what the data actually is

**Wiring diagrams as graphs.** Complete or large connectomes now exist at wildly different scales: the 302-neuron worm *C. elegans* [1], the ~139,000-neuron fruit-fly brain [2], and the MICrONS cubic millimeter of mouse visual cortex (>200,000 cells, ~523 million synapses) [3,4]. All are the same kind of object as our napkins: dots and numbered arrows. That shared format is what makes cross-species comparison thinkable at all.

**Function.** MICrONS recorded activity in ~75,000 neurons while the mouse watched visual stimuli [3,4]. In the fly, tuning for well-studied cell types (e.g., T4/T5 motion detectors) comes from decades of literature rather than one co-registered experiment — useful but noisy labels.

**The model.** Paper 1's *graph neural network* is a gossip procedure: each neuron's "note card" of numbers is passed along arrows (weighted by synapse count) and rewritten with learned mixing recipes, over a few rounds, until each card summarizes the neuron's wiring neighborhood and is read out as a tuning prediction [8]. (Friendly background: 3Blue1Brown, https://www.3blue1brown.com/topics/neural-networks.)

**The honest starting point.** Paper 1's coregistered MICrONS subgraph — 12,894 neurons, 8,128 coregistered edges (mean in+out degree 1.26) — produced a *negative* headline: the wiring-aware GNN (R² ≈ 0.04) did not beat a wiring-free feature baseline (R² ≈ 0.06), and shuffling arrows (keeping each neuron's arrow count) changed nothing. **That hangs over everything here**: we are testing the generalization of models whose within-area wiring signal is currently weak, so small transfer effects need extra care.

## The three transfer regimes, on the napkins

"Moving the model to the second napkin" can mean three things, strictest to gentlest:

1. **Zero-shot transfer.** Apply the left-napkin model to the right napkin untouched. No retraining — the exam with no extra study. The purest test of "did it learn a general rule?"
2. **Feature-space alignment.** Keep the model fixed, but *translate* the right napkin into left-napkin language first: relabel both in the shared vocabulary of Paper 2's motif counts and cell-type labels ("converges onto an excitatory neuron", "participates in a feedforward triplet"), so the model sees familiar descriptors. A glossary, not new lessons. One concrete way to *check* an alignment: compute the cosine similarity between a target neuron's translated feature vector $`u`$ and a source neuron's vector $`v`$,

```math
\cos\theta = \frac{u \cdot v}{\lVert u \rVert \, \lVert v \rVert},
```

which for $`u = (3, 1)`$ and $`v = (3, 4)`$ is $`13 / (\sqrt{10} \cdot 5) \approx 0.82`$ — aligned on convergence, drifting on triplets, matching the point-cloud picture in Road 3 above.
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

### The many roads to transfer

The three regimes — zero-shot, alignment, fine-tuning — are one idea ("move the rule, not the napkin") seen through three doors.

**Road 1: automata (a transition table you may or may not edit).** Think of the trained model as a big transition table: row = input pattern, action = mixing-recipe numbers to apply. *Worked example:* a toy table with 3 rules — R1 "if many incoming arrows, predict high OSI", R2 "if layer 4, add 0.1", R3 "if converging partners share tuning, add 0.2". **Zero-shot:** apply the table to the right napkin untouched — W, X, Y, Z get processed by R1–R3 verbatim. **Fine-tuning:** patch table entries — after seeing 5 labeled Z-napkin neurons, R2 becomes "add 0.0" — a few edited cells, table otherwise intact. **Alignment:** leave the table alone but rename the inputs so old rows match new patterns ("what the fly calls a T4 input column, the table reads as layer 4"). *What this road buys you:* the three regimes differ in exactly one thing — *what is allowed to change*: nothing, the vocabulary, or a few cells. *What it costs you:* a real GNN is not an editable table; the "cells" are thousands of shared weights, so one edit touches many implicit rows.

**Road 2: category-flavored composition (transfer as a translator that must respect arrows).** Both napkins are small worlds of dots and composable arrows. Alignment is a *translation* T from right-napkin objects to left-napkin language, and the demand is that T respect composition: the translation of a two-hop path W ⇢ Z must be a two-hop path in the target language. *Worked example:* T(W) = A, T(X) = B, T(Y) = C, T(Z) = D on our two napkins. Then the path W → Y → Z translates to A → C → D — structure preserved, so the left-napkin rule applies. A translator that sent Y to D would break the path, and no rule could survive it. Motif features (Paper 2) are precisely a shared compositional vocabulary: "converges onto an excitatory neuron" means the same diagram in mouse and fly. *What this road buys you:* "the rule travels" becomes "a structure-respecting translation exists", a sharp and falsifiable statement. *What it costs you:* between species, no exact neuron-to-neuron translation exists at all — only motif-level approximate ones — so this road also explains *why* cross-species transfer is the hard column of the matrix.

**Road 3: information theory by counting (fine-tuning as a question budget).** How many yes/no questions about the right napkin must the labels answer before the model works there? *Worked example:* suppose the right-napkin rule differs from the left-napkin rule in 1 unknown coefficient that can take 8 values — log2(8) = 3 questions. Each labeled neuron that says "too high / too low" answers about 1 question (halving the candidates: 8 → 4 → 2 → 1), so ~3 labels should suffice; if instead the whole rulebook is different, the budget is enormous and no small label set will close it. The fine-tuning curve — R² versus labeled-neuron budget — is this counting argument made into a plot. *What this road buys you:* "most of the rule transferred" gets a unit: how few questions remained. *What it costs you:* real labels answer fractional, noisy questions, so the budget is an idealization — a lower bound, not a guarantee.

## The generalization matrix and the transfer gap

The central deliverable is a **generalization matrix**: rows are training distributions (VISp; pooled mouse; fly), columns are evaluation distributions, and each cell holds held-out predictive performance. The diagonal — train and test on the *same* napkin — is the easy case. The off-diagonal is where truth lives.

Scoring uses **R²**: the fraction of variation in tuning the model explains, where 0 means "no better than guessing the average". Formally, $`R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2},`$ with truths $`y_i`$, predictions $`\hat{y}_i`$, and mean $`\bar{y}`$ (Seeing Theory builds this intuition interactively: https://seeing-theory.brown.edu/; StatQuest has short videos: https://statquest.org/video-index/). The key derived quantity:

> **Transfer gap = R²(source → source) − R²(source → target)**
>
> **Plain sentence:** how much accuracy the model loses moving from the napkin it trained on to a new napkin — a small gap means the rule travels; a big gap means it was local knowledge.

In rendered LaTeX:

```math
\Delta_{\mathrm{transfer}} = R^2_{\mathrm{source} \to \mathrm{source}} \;-\; R^2_{\mathrm{source} \to \mathrm{target}}
```

*Tiny-number check:* with the hit rates from the primer — 0.90 at home, 0.45 abroad — the gap is $`0.90 - 0.45 = 0.45`$, the subtraction anyone can recompute.

### The many roads to the generalization matrix

The matrix itself deserves two readings.

**Road 1: linear algebra as a score table.** The generalization matrix is literally a table where row = training napkin, column = test napkin, cell = held-out R². *Worked example:* a toy 2×2 version — train VISp: test VISp 0.30, test VISlm 0.22; train VISlm: test VISp 0.10, test VISlm 0.28. Reading one row answers "how far does this napkin's rule travel?" (VISp's rule travels better: 0.22 > 0.10). Reading one column answers "how easy is this napkin to predict from *anywhere*?" The diagonal cells (0.30, 0.28) are the ceiling each off-diagonal cell is compared against, and the transfer gaps are 0.08 and 0.18 — subtractions along rows. *What this road buys you:* the entire empirical claim of the paper is one table; asymmetry (VISp→VISlm 0.22 versus VISlm→VISp 0.10) is a fact no single number could show. *What it costs you:* each cell compresses thousands of per-neuron errors into one number — the failure taxonomy exists to re-expand the interesting cells.

**Road 2: geometry (the matrix as a map of distances).** Turn the table on its side: think of each napkin as a city and each off-diagonal cell as measuring the *road distance* between cities in rule-space. *Worked example:* with the toy numbers above, the VISp→VISlm "distance" is the gap 0.08 and VISlm→VISp is 0.18 — roads in rule-space are one-way, unlike road maps, so the table is allowed to be asymmetric; the fly column is like a city across water, reachable only if a bridge (shared motif vocabulary) exists. *What this road buys you:* "areas form a cluster, species sit apart" becomes a map-like picture you can navigate. *What it costs you:* a distance map invites averaging, and averaging is the enemy here — the paper's guardrail is to report discrepant cells, not smooth them away.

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
- **Negative transfer:** R²(transfer model) < R²(target-only baseline) In symbols: $`R^2_{\mathrm{transfer}} < R^2_{\mathrm{target\text{-}only\ baseline}} \implies \text{the imported rule hurt.}`$ — *imported "knowledge" actually hurt, meaning source and target follow different rules.*
- **Feature drift:** distance between the distribution of motif features in source vs. target — *how different the two wiring languages are before we even ask the model anything.* (Background: StatQuest https://statquest.org/video-index/; Seeing Theory https://seeing-theory.brown.edu/; 3Blue1Brown https://www.3blue1brown.com/topics/neural-networks)

## What success looks like

Best case: a generalization matrix whose off-diagonal entries stay high under zero-shot transfer, with Paper 2's motifs as the shared feature language — evidence that function-from-wiring rules are area-general and partly species-general. Equally publishable: a clean map of *where* transfer fails and why, including the honest possibility that Paper 1's weak wiring signal (on the sparse coregistered graph) means there is currently little rule to transfer — which becomes a concrete requirement for Paper 4's dense-graph methods. The *C. elegans* connectome [1] anchors the structural comparisons as a fully specified reference point.

## Choosing your road

Pick one door per idea; they all lead to the same matrix. If you think in sets and descriptions, take the lookup-table-versus-rule road — generalization is compression. If you think in counts, the frequency road turns transfer into two fractions and a subtraction, and the question-budget road tells you what a fine-tuning curve means. If you think in pictures, the geometry roads show transfer as the gap between two point clouds and the matrix as a one-way road map. If you think in code, the automata road makes the three transfer regimes differ only in what may be edited: nothing, the vocabulary, or a few cells. If you think in diagrams, the composition road makes "the rule travels" mean "a translator exists that respects arrows" — which also explains why the fly column is the hardest. All roads meet at the same honest caveat: on Paper 1's sparse graph there is currently little rule to transfer, so every small off-diagonal effect must survive the nulls before it means biology.

## Learn more (verified links)

Each link was checked to load and match the topic.

**Graph theory and GNNs**
- [Graph theory (Wikipedia)](https://en.wikipedia.org/wiki/Graph_theory) — nodes, edges, and weights: the shared format that makes two napkins (mouse and fly) comparable at all.
- [Kipf & Welling, GCN (arXiv:1609.02907)](https://arxiv.org/abs/1609.02907) — the message-passing model whose rules this paper tries to move between napkins.

**Similarity and feature spaces**
- [Cosine similarity (Wikipedia)](https://en.wikipedia.org/wiki/Cosine_similarity) — the dot-product-over-lengths formula used to check whether aligned feature vectors really match.
- [StatQuest video index](https://statquest.org/video-index/) — short lessons on R-squared, cosine similarity, and cross-validation, all of which appear in the generalization matrix.

**R² and evaluation**
- [Coefficient of determination (Wikipedia)](https://en.wikipedia.org/wiki/Coefficient_of_determination) — the formal R² definition, including why it can go negative (exactly the negative-transfer case).

**Probability and information**
- [Seeing Theory](https://seeing-theory.brown.edu/) — interactive probability and regression intuition behind the hit-rate counting and fine-tuning curves.
- [Entropy (information theory) (Wikipedia)](https://en.wikipedia.org/wiki/Entropy_(information_theory)) — the log₂ question-counting formalized; the fine-tuning "question budget" is entropy by another name.

**Negative results in science**
- [Null result (Wikipedia)](https://en.wikipedia.org/wiki/Null_result) — why a well-mapped transfer *failure* is a publishable answer, not a non-result.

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
