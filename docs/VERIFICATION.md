# Software verification record — Paper 3

**Scope.** This record covers the repository's own documentation tooling: the
figure renderer, the repository checks, and the mutation harness. It is a
record about software, not about neuroscience. **No empirical result of any
kind is reported here**, and nothing below establishes a scientific claim.

**What was executed.** The commands are the ones the README's "Use and
validation" section lists, and the continuous-integration workflow runs the
same three on every push to `main`.

| Command | What it establishes |
|---|---|
| `python tools/check_docs_consistency.py` | The claims the documents make about themselves hold: relative links resolve, relative issue links climb to this repository's issue tracker, the tracked figures are byte-identical to a fresh rendering, every figure caption names the stages its figure shows, no document claims a table or figure number the pre-registered register reserves, the Paper 1 numbers quoted here agree with each other, and the worked examples are arithmetically self-consistent. |
| `python tools/render_figures.py --check` | The two tracked figures match a fresh rendering of the committed node and edge tables, and both Mermaid sources match those tables. |
| `python tools/check_guards.py` | Every check above can fail: the harness breaks one claim at a time in a scratch copy and requires the matching check to report the break. |

**What this record does NOT establish.**

- **No empirical result.** No MICrONS data was accessed, no FlyWire data was
  read, no model was trained, and no transfer score was computed. The
  generalization matrix of `docs/RESULTS.md` remains empty because the
  authorizing issues have not closed.
- **No scientific claim is verified.** These checks read this repository's own
  text. They cannot say whether the pre-registered protocol is the right one,
  whether a wiring rule transfers across areas or species, or whether the
  motif feature set is the right common currency.
- **Coverage was not measured.** The checks verify named claims; they are not a
  statement that every sentence in the documentation is correct.
- **The issue-map check verifies existence, not completion.** It confirms that
  the issues the documents cite exist. It does not evaluate whether the work
  those issues describe has been done.
- **The `code-claim` check is a ratchet, not a test of the analysis.** It
  fails only when `src/` or `tests/` appears while the documentation still
  describes the analysis code as uncommitted. It runs no model.
- **The continuous-integration run confirms execution, not correctness.** It
  shows that the checks run as documented on three Python versions and that
  every mutation is caught. The workflow was added by the same work that
  produced this record, so it cannot vouch for the checks that predate it.

**What changed in the tree.** The concept figure was a 693 KB raster that
depicted none of the pipeline its caption described, and the data-workflow
figure attributed the mouse's measured function data and the fly's noisy
literature labels to the wrong datasets. Both are now deterministic SVGs
rendered from committed tables, and the captions name the stages the figures
show. The relative issue links in `docs/` climbed one level too few and
resolved to a 404; the status list in `docs/METHODS.md` claimed a test
harness and a scaffolding that were never committed. The checks above are what
keep those corrections true.
