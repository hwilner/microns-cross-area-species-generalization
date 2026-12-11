# Data workflow figure — Paper 3: Cross-Area and Cross-Species Generalization

**Caption.** The two datasets that this paper compares, and how each becomes a graph dataset. The MICrONS mouse volume contributes its wiring and the function data measured in vivo in the same mice; the FlyWire whole-brain connectome contributes its wiring and the noisy literature cell-type labels that are not co-registered with imaging. Both are written in a shared feature format, so the two datasets are comparable graph datasets for transfer evaluation.

```mermaid
flowchart LR
    MS["volumetric EM volume<br/>of mouse visual cortex<br/>VISp / VISlm / VISal / VISrl"]
    MF["Measured function data<br/>co-registered two-photon, ~75k neurons"]
    MW["Mouse wiring graph"]
    FS["FlyWire whole-brain connectome<br/>~139k neurons, 54.5M synapses"]
    FL["Noisy literature cell-type labels<br/>not co-registered with imaging"]
    FW["Fly wiring graph"]
    OUT["Shared feature format<br/>comparable graph datasets"]
    MS --> MW
    MF --> MW
    MW --> OUT
    FS --> FW
    FL --> FW
    FW --> OUT
```

**Rendered figure:** ![Data workflow](02-data-collection.svg)

## Where the figure comes from

The rendered figure and the Mermaid source above are both generated from a single table of nodes and edges in `tools/render_figures.py`, the same tool that renders the concept figure. The renderer uses only the Python standard library and produces the same bytes on every run, so the tracked figure is byte-identical to a fresh rendering.

Regenerate and verify:

```bash
python tools/render_figures.py
python tools/render_figures.py --check
```

The stages this figure shows are the ones the caption in `docs/EXTENDED_INTRODUCTION.md` names, and `tools/check_docs_consistency.py` verifies that every stage the caption names appears in the rendered figure and in the figure's alt text.
