# Introduction — Paper 3: Cross-Area and Cross-Species Generalization

![Concept figure: a model trained on mouse VISp wiring is moved to new cortical areas and to the fly visual system under three transfer regimes — zero-shot, feature alignment and fine-tune — with every cell of the generalization matrix recording held-out R-squared, a transfer gap measuring the skill lost in the move, and a negative-transfer map marking where the rule fails](figures/01-concept-schematic.svg)

*Concept figure. The Paper 3 pipeline at a glance: train on one wiring diagram (mouse VISp wiring), then move the model to new cortical areas and to the fly visual system under three transfer regimes — zero-shot, feature alignment, fine-tune; every cell of the generalization matrix records held-out R² per train×test pair, the transfer gap measures how much skill the move costs, and the negative-transfer map shows where the rule fails. (Mermaid source: `figures/concept_figure.md`.)*

**Series note:** This is **Paper 3 of 4** in the MICrONS function-from-wiring series. **It builds on Paper 1** (`microns-tuning-from-wiring-benchmark` — models and benchmark) **and Paper 2** (`microns-connectome-gnn-interpretability` — transferable motif feature set). Paper 4 uses this paper's failure analysis to define scaling targets.

## Background

Every connectomics result faces the same skeptical question: is it a general principle, or an accident of one animal, one area, one reconstruction? The history of the field makes the question vivid. The first complete connectome, the 302-neuron nervous system of *C. elegans* reconstructed by White and colleagues from serial electron micrographs, revealed an essentially invariant wiring pattern across individuals — strong evidence of genetically specified structure [1]. Decades later, the FlyWire project produced a complete wiring diagram of an adult *Drosophila* brain: ~139,000 neurons and 54.5 million synaptic connections [2], densely annotated and cell-typed across the whole brain [10]. Fly connectome-constrained models then showed that wiring alone, when embedded in a computational model, can predict neural activity across the fly visual system with remarkable fidelity [3]. Most recently, the IARPA-funded MICrONS project reconstructed a cubic millimeter of mouse visual cortex — >200,000 cells, ~523 million synapses — spanning primary visual cortex (VISp) and the higher visual areas VISlm, VISal, and VISrl, with matched in vivo two-photon calcium imaging of ~75,000 neurons [4,5]. Within this volume, Ding et al. identified a general wiring rule — like-to-like connectivity among excitatory neurons sharing similar visual responses [6] — and Schneider-Mizell et al. provided a census of cell-type-specific inhibitory circuitry [7].

These datasets differ in species (nematode, fly, mouse), scale (302 to ~200,000 neurons), and completeness, but they share a graph structure: neurons as nodes, synapses as edges. Graph neural networks, which learn node representations by message passing over edges [8] and scale to large graphs through sampling-based aggregation [11], therefore define a single modeling framework applicable to all of them. This raises a question none of the individual studies could answer: **do function-from-wiring relationships learned in one cortical area transfer to other areas, and do they transfer across species?**

Transfer is the strongest available test that a learned structure–function relationship reflects biology rather than dataset idiosyncrasy. A GNN trained on VISp that predicts tuning in VISlm without retraining has captured something about cortical organization, not about a particular imaging session. A motif feature set distilled from mouse (Paper 2) that is also predictive in fly — whose visual system evolved independently for hundreds of millions of years yet solves similar computational problems — would be evidence for a universal design principle, echoing the finding that connectome-constrained models succeed in fly [3]. Conversely, mapping *where transfer fails* localizes which aspects of structure–function coupling are area- or species-specific. Deep models of visual cortex have proven powerful [9], but they are always fit to one dataset; nothing is known about their cross-dataset transportability in connectomic settings.

## Prior work and gap

Cross-area comparisons within MICrONS exist at the descriptive level [4], and cross-species comparisons of connectome *statistics* (degree distributions, motifs, small-worldness) have a long history spanning *C. elegans*, fly, and mouse [1,2]. What does not exist is a **learned-models generalization study**: training function-predictive GNNs in one area/species and evaluating them, zero-shot and fine-tuned, in others, using the interpretable motif features from Paper 2 as the common currency. The fly literature shows wiring constrains activity within one brain [3]; the mouse literature shows wiring rules within one volume [6,7]; neither tests whether the *learned mapping itself* generalizes.

## Research questions

1. Do GNNs trained on MICrONS VISp transfer zero-shot to higher visual areas (VISlm, VISal, VISrl)? How much accuracy is recovered by fine-tuning, and with how few labeled neurons?
2. Which wiring features — specifically, the minimal motif set from Paper 2 — transfer unchanged across areas and across species (mouse → fly), and which must be re-learned?
3. Where does negative transfer occur, and does it align with known anatomical/functional differences between areas and species?
4. Is the like-to-like wiring rule [6] predictive of tuning in the fly visual system, where functional labels derive from the literature rather than co-registered imaging?

## Data

| Resource | Contents | Scale | Access |
|---|---|---|---|
| MICrONS mm³ EM + functional | Multi-area connectome with co-registered tuning | >200k cells, ~0.5B synapses, ~75k imaged neurons across VISp/VISlm/VISal/VISrl | Open (microns-explorer.org) |
| FlyWire (FAFB) whole-brain connectome | Complete adult *Drosophila* brain wiring, cell types | ~139k neurons, 54.5M synapses | Open (codex.flywire.ai) |
| Fly functional labels | Literature-derived cell-type tuning (e.g., T4/T5 direction selectivity) | Thousands of typed neurons | Literature, noisy |
| *C. elegans* connectome | Complete wiring, historical anchor | 302 neurons | Open (literature) [1] |
| Papers 1–2 artifacts | Trained models, benchmark splits, motif feature set | Internal | This series |

## Methods

We construct a **generalization matrix**: rows are training distributions (VISp; pooled MICrONS; fly visual system), columns are evaluation distributions, cells are held-out predictive performance under three transfer regimes — zero-shot, feature-space alignment (mapping MICrONS and FlyWire graphs into a shared cell-type/motif feature space [10]), and fine-tuning with varying label budgets. The transferable representation is Paper 2's distilled motif feature set, evaluated both as direct GNN inputs and as alignment anchors. Cross-species analysis is restricted to homologous-style computations where functional labels are reliable (e.g., direction selectivity in fly T4/T5 vs. mouse direction-selective neurons), acknowledging that no true homology exists between fly and mammalian visual circuits. Negative-transfer diagnostics include per-area residual analysis, feature-drift measurements, and comparison against within-area chance baselines from Paper 1. Fly functional labels are treated as noisy and uncertainty is propagated via label-noise-robust losses and sensitivity analysis.

## Expected contributions

1. The first **generalization matrix for function-from-wiring** across cortical areas and across species (mouse, fly, with *C. elegans* as a structural reference).
2. A principled identification of which structure–function relationships are universal vs. area- or species-specific.
3. A failure analysis (where and why transfer breaks) that defines the fidelity targets Paper 4's scaled-up methods must preserve.

## Scope and boundary

This repository contains planning, software, and synthetic-data tests. Cross-species functional labels come from the published literature and are noisy by construction; conclusions about species differences are bounded by that label quality. We do not claim fly–mouse homology at the circuit level. Transfer success/failure is a statement about our models and features, not a direct measurement of evolutionary conservation.

## References

1. White, J. G., Southgate, E., Thomson, J. N. & Brenner, S. The structure of the nervous system of the nematode *Caenorhabditis elegans*. *Philosophical Transactions of the Royal Society of London. Series B, Biological Sciences* 314, 1–340 (1986). DOI: 10.1098/rstb.1986.0056
2. Dorkenwald, S., Matsliah, A., Sterling, A. R. et al. Neuronal wiring diagram of an adult brain. *Nature* 634, 124–138 (2024). DOI: 10.1038/s41586-024-07558-y
3. Lappalainen, J. K. et al. Connectome-constrained networks predict neural activity across the fly visual system. *Nature* 634, 1132–1140 (2024). DOI: 10.1038/s41586-024-07939-3
4. MICrONS Consortium et al. Functional connectomics spanning multiple areas of mouse visual cortex. *Nature* 640, 435–447 (2025). DOI: 10.1038/s41586-025-08790-w
5. Turner, N. L., Macrina, T., Bae, J. A. et al. Reconstruction of neocortex: Organelles, compartments, cells, circuits, and activity. *Cell* 185, 1082–1100 (2022). DOI: 10.1016/j.cell.2022.01.023
6. Ding, Z., Fahey, P. G., Papadopoulos, S. et al. Functional connectomics reveals general wiring rule in mouse visual cortex. *Nature* 640, 459–469 (2025). DOI: 10.1038/s41586-025-08840-3
7. Schneider-Mizell, C. M. et al. Inhibitory specificity from a connectomic census of mouse visual cortex. *Nature* 640, 448–458 (2025). DOI: 10.1038/s41586-024-07780-8
8. Kipf, T. N. & Welling, M. Semi-supervised classification with graph convolutional networks. *International Conference on Learning Representations (ICLR)* (2017). arXiv:1609.02907
9. Bashivan, P., Kar, K. & DiCarlo, J. J. Neural population control via deep image synthesis. *Science* 364, eaav9436 (2019). DOI: 10.1126/science.aav9436
10. Schlegel, P., Yin, Y., Bates, A. S. et al. Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature* 634, 139–152 (2024). DOI: 10.1038/s41586-024-07686-5
11. Hamilton, W. L., Ying, R. & Leskovec, J. Inductive representation learning on large graphs. *Advances in Neural Information Processing Systems 30 (NeurIPS)* (2017). arXiv:1706.02216
