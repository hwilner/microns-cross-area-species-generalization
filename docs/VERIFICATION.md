# Software verification record — Paper 3

**Scope.** This record covers the repository's own documentation tooling: the
figure renderer, the repository checks, and the mutation harness. It is a
record about software, not about neuroscience. **No empirical result of any
kind is reported here**, and nothing below establishes a scientific claim.

**What was executed.** The commands below are the ones the README's "Use
and validation" section points at. The continuous-integration workflow runs
the same checks on every push to `main`: the documentation checks on Python
3.10, 3.11 and 3.12, the figure check, the mutation harness, and the issue
lookup, which needs a GitHub token and is therefore a job of its own.

| Command | What it establishes |
|---|---|
| `python tools/check_docs_consistency.py` | The claims the documents make about themselves hold: relative links resolve, relative issue links climb to this repository's issue tracker, the tracked figures are byte-identical to a fresh rendering, every figure caption names the stages its figure shows, no document claims a table or figure number the pre-registered register reserves, the Paper 1 numbers quoted here agree with each other, and the worked examples are arithmetically self-consistent. |
| `python tools/render_figures.py --check` | The two tracked figures match a fresh rendering of the committed node and edge tables, and both Mermaid sources match those tables. |
| `python tools/check_guards.py` | Every check above can fail: the harness breaks one claim at a time in a scratch copy and requires the matching check to report the break. It also proves that a check which could not run is reported as a skip rather than as a pass, and that the GitHub transport survives a trust store that rejects the certificate. |
| `python tools/check_docs_consistency.py --only issue-map --require` | Every issue the documents cite exists in this repository. `--require` makes the command fail when the check could not run, so a green run always means the issues were really looked up. |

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
  those issues describe has been done. It also needs a GitHub token and the
  GitHub API to be reachable; without them it reports a skip, and `--require`
  turns that skip into a failure so that it can never be mistaken for a pass.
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

The workflow's first run also exposed a defect in the checker itself: it
demanded a certificate-authority file that exists only on the machine that
developed this repository, so the issue-map job aborted on a runner that has
no such file. The checker now uses the system trust store unless that local
authority is present, and the mutation harness gained three proofs that hold
without a network: the checker survives an absent local authority, the
transport falls back to the next trust store when a certificate is rejected,
and a check that could not run is reported as a skip that `--require` turns
into a failure.
