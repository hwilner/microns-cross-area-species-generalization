"""Prove that every documentation check in this repository can fail.

A check that cannot fail is worse than no check, because it looks like
coverage. This harness copies the tracked tree into a scratch directory, breaks
one thing at a time, and asserts that the matching check reports the break.
A mutation that applies nothing is itself a failure: the harness reports how
many mutations it actually applied.

Usage::

    python tools/check_guards.py
"""

import os
import shutil
import ssl
import sys
import tempfile
import urllib.error
import urllib.request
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


def _unreachable_api_is_not_a_pass() -> list:
    """Prove that a check which could not run is not reported as a pass.

    The issue-map check talks to the GitHub API. When that API cannot be
    reached, the check has verified nothing, so it must report a skip and
    the command must fail when it was asked to require the check.

    Returns:
        A list of failure descriptions; empty when the behaviour holds.
    """
    failures = []
    original = checks._github_response
    previous_token = os.environ.get("GITHUB_TOKEN")
    os.environ["GITHUB_TOKEN"] = "guard-harness-token"
    checks._github_response = lambda url, token: "unreachable"
    try:
        results = checks.run_checks(checks.REPO_ROOT, ["issue-map"])
        if results[0][1] is not None:
            failures.append(
                "the issue-map check reported a result even though the API "
                "was unreachable"
            )
        if checks.main(["--only", "issue-map"]) != 0:
            failures.append(
                "the command failed even though it was not asked to require "
                "the check to have run"
            )
        if checks.main(["--only", "issue-map", "--require"]) == 0:
            failures.append(
                "the command succeeded even though the issue-map check could "
                "not run and --require was given"
            )
    finally:
        checks._github_response = original
        if previous_token is None:
            os.environ.pop("GITHUB_TOKEN", None)
        else:
            os.environ["GITHUB_TOKEN"] = previous_token
    if not failures:
        print(
            "CAUGHT unreachable-api-is-not-a-pass: the issue-map check "
            "reported a skip and --require failed the command"
        )
    return failures


def _missing_local_certificate_authority_is_survivable() -> list:
    """Prove that the checker does not demand a certificate authority file.

    The machine that developed this repository trusts the network through a
    certificate authority that lives at a fixed path. A runner elsewhere
    does not have that file, and asking for it by name aborts the check
    instead of falling back to the system trust store, so the checker must
    only use the local authority when it is actually there.

    Returns:
        A list of failure descriptions; empty when the behaviour holds.
    """
    failures = []
    original_create = ssl.create_default_context
    original_exists = Path.exists

    def refuse_cafile(*arguments, **keywords):
        """Stand in for the trust store builder and reject a named file."""
        if "cafile" in keywords:
            raise FileNotFoundError("the local certificate authority is absent")
        return original_create(*arguments, **keywords)

    def missing_everywhere(self):
        """Report every path as absent."""
        return False

    ssl.create_default_context = refuse_cafile
    Path.exists = missing_everywhere
    try:
        contexts = checks._ssl_contexts()
    except Exception as error:
        failures.append(
            "the checker aborted when the local certificate authority was "
            "absent: " + str(error)
        )
        contexts = []
    finally:
        ssl.create_default_context = original_create
        Path.exists = original_exists
    if len(contexts) != 1:
        failures.append(
            "the checker built " + str(len(contexts)) + " trust stores without "
            "the local certificate authority, not one"
        )
    return failures


def _transport_falls_back_to_the_next_trust_store() -> list:
    """Prove that the GitHub transport survives a trust store that fails.

    The check must try the next trust store when a certificate is rejected,
    and it must report the failure to reach the API as a skip rather than
    as a broken document. Both are proved without touching the network.

    Returns:
        A list of failure descriptions; empty when the behaviour holds.
    """
    failures = []
    original_contexts = checks._ssl_contexts
    original_urlopen = urllib.request.urlopen
    attempts = []

    def rejected_context():
        """Return a trust store that trusts no certificate authority."""
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        return context

    class _FakeResponse:
        """Stand in for a successful response body."""

        def read(self):
            """Return the fake body."""
            return b"{}"

        def __enter__(self):
            """Enter the context manager."""
            return self

        def __exit__(self, *arguments):
            """Leave the context manager."""
            return False

    def fake_urlopen(request, context=None, timeout=None):
        """Reject the first certificate and accept the second."""
        attempts.append(context)
        if len(attempts) == 1:
            raise urllib.error.URLError(
                ssl.SSLCertVerificationError("certificate verify failed")
            )
        return _FakeResponse()

    checks._ssl_contexts = lambda: [rejected_context(), ssl.create_default_context()]
    urllib.request.urlopen = fake_urlopen
    try:
        body = checks._github_response("https://api.github.com/", "token")
    finally:
        checks._ssl_contexts = original_contexts
        urllib.request.urlopen = original_urlopen
    if body != "{}":
        failures.append(
            "the transport did not fall back to the next trust store; it "
            "returned " + repr(body)
        )
    if len(attempts) != 2:
        failures.append(
            "the transport tried " + str(len(attempts)) + " trust stores, not two"
        )
    return failures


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

    failures.extend(_unreachable_api_is_not_a_pass())
    failures.extend(_missing_local_certificate_authority_is_survivable())
    failures.extend(_transport_falls_back_to_the_next_trust_store())

    if failures:
        print(chr(10) + "FAIL: the checks are not able to fail", file=sys.stderr)
        for failure in failures:
            print("  - " + failure, file=sys.stderr)
        return 1

    print(
        chr(10) + "PASS: all " + str(applied)
        + " mutations were applied and caught, a check that could not run was "
        + "not reported as a pass, and the GitHub transport survives a trust "
        + "store that rejects the certificate"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
