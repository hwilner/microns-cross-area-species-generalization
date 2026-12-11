"""Prove that every documentation check in this repository can fail.

A check that cannot fail is worse than no check, because it looks like
coverage. This harness copies the tracked tree into a scratch directory, breaks
one thing at a time, and asserts that the matching check reports the break.
A mutation that applies nothing is itself a failure: the harness reports how
many mutations it actually applied.

Usage::

    python tools/check_guards.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs_consistency as checks  # noqa: E402 - the sibling tool lives beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]


def _replace(root: Path, relpath: str, old: str, new: str) -> bool:
    """Replace a string in a file of the scratch tree.

    Args:
        root: The scratch repository root.
        relpath: The repository-relative path of the file to edit.
        old: The text to replace.
        new: The replacement text.

    Returns:
        True when the replacement was applied.
    """
    path = root / relpath
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if old not in text:
        return False
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return True


def _break_relative_link(root: Path) -> bool:
    """Point a relative link at a file that does not exist.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "(docs/METHODS.md)",
        "(docs/METHODS-ABSENT.md)",
    )


def _shallow_issue_link(root: Path) -> bool:
    """Give an issue link in a subdirectory one level too few.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/RESULTS.md",
        "../../../issues/2)",
        "../../issues/2)",
    )


def _corrupt_tracked_figure(root: Path) -> bool:
    """Change one character of a tracked figure.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    path = root / "docs" / "figures" / "01-concept-schematic.svg"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if "Generalization matrix" not in text:
        return False
    path.write_text(
        text.replace("Generalization matrix", "Generalization matrices", 1),
        encoding="utf-8",
    )
    return True


def _diverge_mermaid_source(root: Path) -> bool:
    """Change the Mermaid source so it no longer matches the canonical pipeline.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/figures/concept_figure.md",
        "held-out R² per train×test pair",
        "held-out accuracy per train×test pair",
    )


def _rename_caption_stage(root: Path) -> bool:
    """Remove a stage from the caption of the concept figure.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/INTRODUCTION.md",
        "the negative-transfer map shows where the rule fails",
        "the rule either holds or it does not",
    )


def _rename_alt_stage(root: Path) -> bool:
    """Remove a stage from the alt text of the concept figure.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/INTRODUCTION.md",
        "a negative-transfer map marking where the rule fails",
        "a map of the outcome",
    )


def _collide_figure_label(root: Path) -> bool:
    """Give a live document a figure number the pre-registered register reserves.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/INTRODUCTION.md",
        "*Concept figure. The Paper 3 pipeline at a glance:",
        "*Figure 1. The Paper 3 pipeline at a glance:",
    )


def _alter_paper_one_degree(root: Path) -> bool:
    """Change the mean in+out degree the extended introduction quotes.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "mean in+out degree 1.26",
        "mean in+out degree 1.64",
    )


def _alter_weighted_sum(root: Path) -> bool:
    """Change the result of the weighted-sum example.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "3 \\cdot 1 + 1 \\cdot 1 = 4",
        "3 \\cdot 1 + 1 \\cdot 1 = 5",
    )


def _alter_cosine(root: Path) -> bool:
    """Change the value the cosine-similarity example states.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "\\approx 0.82",
        "\\approx 0.92",
    )


def _alter_transfer_gap(root: Path) -> bool:
    """Change the value the transfer-gap example states.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "0.90 - 0.45 = 0.45",
        "0.90 - 0.45 = 0.35",
    )


def _alter_expectation(root: Path) -> bool:
    """Change the value the expectation example states.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "is $" + chr(96) + "0.45" + chr(96) + "$.",
        "is $" + chr(96) + "0.55" + chr(96) + "$.",
    )


def _add_analysis_package(root: Path) -> bool:
    """Create the src/ directory the documentation says is not committed.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    package = root / "src"
    if package.exists():
        return False
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    return True


# Each entry names the check that must catch the mutation.
MUTATIONS = (
    ("broken-relative-link", "links", _break_relative_link),
    ("shallow-issue-link", "issue-links", _shallow_issue_link),
    ("corrupted-tracked-figure", "figure", _corrupt_tracked_figure),
    ("diverged-mermaid-source", "figure", _diverge_mermaid_source),
    ("renamed-caption-stage", "caption-stages", _rename_caption_stage),
    ("renamed-alt-stage", "caption-stages", _rename_alt_stage),
    ("figure-label-outside-register", "numbering", _collide_figure_label),
    ("altered-paper-one-degree", "paper-one-facts", _alter_paper_one_degree),
    ("altered-weighted-sum", "worked-examples", _alter_weighted_sum),
    ("altered-cosine", "worked-examples", _alter_cosine),
    ("altered-transfer-gap", "worked-examples", _alter_transfer_gap),
    ("altered-expectation", "worked-examples", _alter_expectation),
    ("unexpected-analysis-package", "code-claim", _add_analysis_package),
)


def _copy_tree(destination: Path) -> None:
    """Copy the tracked tree into a scratch directory.

    Args:
        destination: The directory to copy into.
    """
    shutil.copytree(
        REPO_ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__"),
    )


def main(argv: list) -> int:
    """Break one thing at a time and check that the right check notices.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        0 when every mutation was caught, 1 otherwise.
    """
    if argv:
        print("this harness takes no arguments", file=sys.stderr)
        return 2

    failures = []
    applied = 0
    for name, check_name, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "tree"
            _copy_tree(root)
            if not mutate(root):
                failures.append(name + ": the mutation applied nothing")
                continue
            applied += 1
            problems = checks.run_checks(root, [check_name])[0][1]
            if problems is None:
                failures.append(
                    name + ": the check " + check_name + " could not run"
                )
                continue
            if not problems:
                failures.append(
                    name + ": the check " + check_name + " did not notice"
                )
                continue
            print("CAUGHT " + name + " by " + check_name + ": " + problems[0])

    if applied != len(MUTATIONS):
        failures.append(
            "only " + str(applied) + " of " + str(len(MUTATIONS))
            + " mutations were applied"
        )

    if failures:
        print(chr(10) + "FAIL: the checks are not able to fail", file=sys.stderr)
        for failure in failures:
            print("  - " + failure, file=sys.stderr)
        return 1

    print(
        chr(10) + "PASS: all " + str(applied)
        + " mutations were applied and caught"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
