"""Check the repository's documentation against the claims it makes.

Every check takes the repository root and returns a list of human-readable
problems; an empty list means the check passed. A check that returns None
could not run and is reported as skipped, which is deliberately distinct from
passing: a check that cannot run has verified nothing. The command exits with
2 when --require is given and a selected check could not run, so that a run
which verified nothing is never mistaken for a clean run.

The checks are deliberately narrow. They verify the claims this repository
makes *about itself* - its links, its figures, the stages its captions name,
the numbers it quotes, and the issues it points at. They do not touch the
pre-registered analysis protocol and they cannot produce a scientific result.

Usage::

    python tools/check_docs_consistency.py
"""

import argparse
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_figures  # noqa: E402 - the sibling tool lives beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]

# The documents that carry the shared reference list and the data table.
CITATION_DOCUMENTS = (
    Path("docs") / "INTRODUCTION.md",
    Path("docs") / "EXTENDED_INTRODUCTION.md",
)

# The document that holds the pre-registered table and figure register.
RESULTS_DOCUMENT = Path("docs") / "RESULTS.md"

# The documents that show the figures and caption them.
FIGURE_DOCUMENTS = (
    Path("docs") / "INTRODUCTION.md",
    Path("docs") / "EXTENDED_INTRODUCTION.md",
)

# The documents whose captions must not claim a pre-registered number.
NUMBERED_DOCUMENTS = CITATION_DOCUMENTS + (Path("README.md"),)

# The default repository, used when the environment does not name one.
DEFAULT_REPOSITORY = "hwilner/microns-cross-area-species-generalization"

# Whitespace that can appear between two words on a single line.
WS = " " + chr(9)

# The square brackets, escaped without writing a backslash in this file.
LB = re.escape("[")
RB = re.escape("]")

LINK_PATTERN = re.compile(
    r"!?" + LB + r"([^" + LB + RB + r"]*)" + RB + r"[(]([^)]+)[)]"
)
ISSUE_LINK_PATTERN = re.compile(r"((?:\.\./)+)issues/([0-9]+)")
CAPTION_PATTERN = re.compile(
    r"^[*]{1,2}(Table|Figure)[ ]+([0-9]+)[.][ ]*", re.MULTILINE
)
ISSUE_PATTERN = re.compile(r"#([0-9]+)")
ALT_TEXT_PATTERN = re.compile(r"!\[([^\]]*)\]")

# The number this repository quotes for the size of the Paper 1 graph, and the
# number its mean in+out degree follows from. Both are checked against the
# arithmetic of the quoted numbers, so the two cannot drift apart.
PAPER_ONE_NEURONS = "12,894"
PAPER_ONE_EDGES = "8,128"
PAPER_ONE_MEAN_DEGREE = "1.26"

# The worked examples, each with the exact text the document states and the
# value that text has to equal. The value is written out rather than parsed
# out of the text, so the check cannot be fooled by a reformatted formula.
WORKED_EXAMPLES = (
    ("weighted sum", "3 \\cdot 1 + 1 \\cdot 1 = 4", "4", 4.0),
    ("dot product", "(3,1) \\cdot (2,4) = 6 + 4 = 10", "10", 10.0),
    ("cosine similarity",
     "13 / (\\sqrt{10}\\cdot 5) \\approx 0.82", "0.82",
     13.0 / (10.0 ** 0.5 * 5.0)),
    ("expectation", "average of $`(0.5, 0.1, 0.3, 0.9)`$ is $`0.45`$", "0.45",
     (0.5 + 0.1 + 0.3 + 0.9) / 4.0),
    ("R-squared", "errors 0.03 vs. 0.35 give $`R^2 \\approx 0.91`$", "0.91",
     1.0 - 0.03 / 0.35),
    ("feature drift", "\\sqrt{0^2 + 3^2} = 3", "3", 3.0),
    ("transfer gap", "0.90 - 0.45 = 0.45", "0.45", 0.90 - 0.45),
    ("hit rate of the trained napkin", "18 of 20 neurons", "0.90",
     18.0 / 20.0),
    ("transfer gap of the toy matrix",
     "the transfer gaps are 0.08 and 0.18", "0.08", 0.30 - 0.22),
)


def tracked_files(root: Path) -> list:
    """Return the repository-relative paths of the tracked files.

    Args:
        root: The repository root.

    Returns:
        A sorted list of repository-relative paths.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=True,
            capture_output=True,
        )
        names = result.stdout.decode("utf-8").split(chr(0))
        return sorted(name for name in names if name)
    except (OSError, subprocess.SubprocessError):
        # A copy of the tree without Git is still checkable; fall back to the
        # filesystem so the mutation harness can run against a scratch copy.
        paths = []
        for path in root.rglob("*"):
            if ".git" in path.parts or not path.is_file():
                continue
            paths.append(path.relative_to(root).as_posix())
        return sorted(paths)


def markdown_files(root: Path) -> list:
    """Return the repository-relative paths of the tracked Markdown files.

    Args:
        root: The repository root.

    Returns:
        A sorted list of repository-relative paths.
    """
    return [name for name in tracked_files(root) if name.endswith(".md")]


def read_text(root: Path, relpath) -> str:
    """Return the text of a repository-relative file.

    Args:
        root: The repository root.
        relpath: The repository-relative path to read.

    Returns:
        The file's text, or an empty string when it is absent.
    """
    path = root / relpath
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def check_links(root: Path) -> list:
    """Verify that every relative link resolves to a file in the tree.

    Issue links are excluded: they address the issue tracker, not a file in
    the tree, and the issue-link check verifies them separately.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every link resolves.
    """
    problems = []
    for name in markdown_files(root):
        text = read_text(root, name)
        base = (root / name).parent
        for _label, target in LINK_PATTERN.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if re.fullmatch(ISSUE_LINK_PATTERN, target):
                # An issue link addresses the issue tracker, not a file
                # in the tree; the issue-link check verifies it.
                continue
            resolved = (base / target.split("#")[0]).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                problems.append(
                    name + ": link " + target + " escapes the repository"
                )
                continue
            if not resolved.exists():
                problems.append(
                    name + ": link " + target + " does not resolve"
                )
    return problems


def check_issue_links(root: Path) -> list:
    """Verify that every relative issue link climbs to the issue tracker.

    GitHub resolves a relative link in a rendered Markdown file against the
    blob URL of that file, so a link written as a relative path has to climb
    past the blob and branch segments as well as the file's own directory.
    This check reproduces that resolution and requires every issue link to
    land on the issue tracker of this repository, which is the only place a
    link to an issue can still work.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every issue link resolves.
    """
    problems = []
    for name in markdown_files(root):
        text = read_text(root, name)
        directory = Path(name).parent
        depth = len(directory.parts) if str(directory) != "." else 0
        for prefixes, number in ISSUE_LINK_PATTERN.findall(text):
            climbs = len(prefixes.split("../")) - 1
            if climbs != depth + 2:
                problems.append(
                    name + ": the link to issue #" + number + " climbs "
                    + str(climbs) + " levels, but a file " + str(depth)
                    + " level(s) below the repository root needs "
                    + str(depth + 2)
                    + " to reach the issue tracker"
                )
    return problems


def check_figures(root: Path) -> list:
    """Verify that the tracked figures match their committed renderer.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the figures are in sync.
    """
    problems = []
    for figure in render_figures.FIGURES:
        problems.extend(render_figures.figure_problems(figure, root))
    return problems


def check_caption_stages(root: Path) -> list:
    """Verify that every figure caption names the stages its figure shows.

    The caption is the arbiter for what a figure has to show. This check
    requires each stage of the renderer's table in the caption and in the alt
    text of the figure, so a figure that no longer depicts the pipeline its
    caption describes cannot pass.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every caption names every stage.
    """
    problems = []
    for figure in render_figures.FIGURES:
        stages = figure["stages"]
        for relpath in FIGURE_DOCUMENTS:
            text = read_text(root, relpath)
            if figure["path"].name not in text:
                continue
            caption = _caption_of(text, figure["path"].name)
            if caption is None:
                problems.append(
                    relpath.as_posix() + ": the figure "
                    + figure["path"].name + " has no caption"
                )
                continue
            for stage in stages:
                if stage.lower() not in caption.lower():
                    problems.append(
                        relpath.as_posix() + ": the caption of "
                        + figure["path"].name + " does not name the stage "
                        + chr(39) + stage + chr(39)
                    )
            alt = _alt_text_of(text, figure["path"].name)
            if alt is None:
                problems.append(
                    relpath.as_posix() + ": the figure "
                    + figure["path"].name + " has no alt text"
                )
                continue
            for stage in stages:
                if stage.lower() not in alt.lower():
                    problems.append(
                        relpath.as_posix() + ": the alt text of "
                        + figure["path"].name + " does not name the stage "
                        + chr(39) + stage + chr(39)
                    )
    return problems


def _caption_of(text: str, figure_name: str):
    """Return the caption that follows the image of a figure.

    Args:
        text: The document text.
        figure_name: The file name of the figure.

    Returns:
        The caption text, or None when the document has none.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if figure_name not in line or not line.lstrip().startswith("!"):
            continue
        for following in lines[index + 1:]:
            stripped = following.strip()
            if not stripped:
                continue
            return stripped
    return None


def _alt_text_of(text: str, figure_name: str):
    """Return the alt text of the image of a figure.

    Args:
        text: The document text.
        figure_name: The file name of the figure.

    Returns:
        The alt text, or None when the document has none.
    """
    for line in text.splitlines():
        if figure_name in line and line.lstrip().startswith("!"):
            match = ALT_TEXT_PATTERN.search(line)
            if match is None:
                return None
            return match.group(1)
    return None


def check_numbering(root: Path) -> list:
    """Verify that no document claims a pre-registered table or figure number.

    The pre-registered register in the results document reserves the table and
    figure numbers the manuscript will use, so no other document may caption
    a table or a figure with one of those numbers. This check also requires
    the register itself to be a consecutive sequence, so a number cannot
    silently disappear from it.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the numbering is consistent.
    """
    problems = []
    results_text = read_text(root, RESULTS_DOCUMENT)
    if not results_text:
        return [RESULTS_DOCUMENT.as_posix() + " is missing"]

    reserved = {"Table": set(), "Figure": set()}
    for kind, number in CAPTION_PATTERN.findall(results_text):
        reserved[kind].add(int(number))
    for kind in ("Table", "Figure"):
        numbers = sorted(reserved[kind])
        if not numbers:
            problems.append(
                RESULTS_DOCUMENT.as_posix() + ": the pre-registered "
                + kind.lower() + " register declares no " + kind.lower()
            )
            continue
        if numbers != list(range(1, len(numbers) + 1)):
            problems.append(
                RESULTS_DOCUMENT.as_posix() + ": the " + kind.lower()
                + " register numbers " + str(numbers)
                + " are not the consecutive sequence "
                + str(list(range(1, len(numbers) + 1)))
            )

    for relpath in NUMBERED_DOCUMENTS:
        text = read_text(root, relpath)
        if not text:
            continue
        for kind, number in CAPTION_PATTERN.findall(text):
            if int(number) in reserved[kind]:
                problems.append(
                    relpath.as_posix() + ": captions " + kind + " "
                    + number + ", which the pre-registered register in "
                    + RESULTS_DOCUMENT.as_posix() + " reserves"
                )
    return problems


def check_paper_one_facts(root: Path) -> list:
    """Verify the Paper 1 numbers this repository quotes.

    The extended introduction quotes the size of the benchmark this paper
    builds on. This check recomputes the mean in+out degree from the quoted
    neuron and edge counts and requires the quoted degree to agree, so the
    three numbers cannot drift apart unnoticed.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the quoted numbers agree.
    """
    problems = []
    text = read_text(root, Path("docs") / "EXTENDED_INTRODUCTION.md")
    if not text:
        return ["docs/EXTENDED_INTRODUCTION.md is missing"]

    if PAPER_ONE_NEURONS not in text or PAPER_ONE_EDGES not in text:
        return [
            "the extended introduction no longer quotes the size of the "
            + "Paper 1 graph, so the quoted numbers cannot be checked"
        ]

    neurons = int(PAPER_ONE_NEURONS.replace(",", ""))
    edges = int(PAPER_ONE_EDGES.replace(",", ""))
    degree = 2.0 * edges / neurons
    if abs(degree - float(PAPER_ONE_MEAN_DEGREE)) > 0.005:
        problems.append(
            "the extended introduction quotes a mean in+out degree of "
            + PAPER_ONE_MEAN_DEGREE + ", but " + PAPER_ONE_EDGES + " edges "
            + "over " + PAPER_ONE_NEURONS + " neurons give "
            + ("%.4f" % degree)
        )
    if PAPER_ONE_MEAN_DEGREE not in text:
        problems.append(
            "the extended introduction no longer states the mean in+out "
            + "degree of the Paper 1 graph, so it cannot be checked"
        )
    return problems


def check_worked_examples(root: Path) -> list:
    """Verify the worked examples the extended introduction promises.

    The extended introduction states that every idea is first worked out on
    a tiny made-up example the reader can check with pencil and paper. This
    check recomputes the arithmetic those examples state, so an example that
    stops being self-consistent fails rather than misleading a reader.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when every example is self-consistent.
    """
    problems = []
    relpath = Path("docs") / "EXTENDED_INTRODUCTION.md"
    text = read_text(root, relpath)
    if not text:
        return [relpath.as_posix() + " is missing"]

    for name, stated, value, expected in WORKED_EXAMPLES:
        if stated not in text:
            problems.append(
                relpath.as_posix() + ": the " + name + " example no longer "
                + "states " + chr(39) + stated + chr(39)
                + ", so it can no longer be checked"
            )
            continue
        if abs(float(value) - expected) > 0.005:
            problems.append(
                relpath.as_posix() + ": the " + name + " example states "
                + value + ", but the values it is built from give "
                + ("%.4f" % expected)
            )
    return problems


def check_code_claim(root: Path) -> list:
    """Verify that the documentation agrees with the tree about the code.

    The documentation states which directories are committed and which are
    planned. This check requires the README's file table and the methods
    document's status list to match the tree: a directory the documents
    list as committed must exist, and a directory that exists must no
    longer be described as planned.

    Args:
        root: The repository root.

    Returns:
        A list of problems; empty when the documentation agrees with the tree.
    """
    problems = []
    tick = chr(96)
    readme = read_text(root, Path("README.md"))
    methods = read_text(root, Path("docs") / "METHODS.md")
    done_section = ""
    if methods:
        _head, _sep, remainder = methods.partition("## Done")
        done_section, _sep, _tail = remainder.partition(chr(10) + "## ")

    for directory in ("src", "tests"):
        exists = (root / directory).exists()
        for line in readme.splitlines():
            stripped = line.strip()
            if not stripped.startswith("| " + tick + directory + "/" + tick):
                continue
            planned = "Planned" in stripped
            if planned and exists:
                problems.append(
                    directory + "/ is committed, but the README still lists "
                    + "it as planned; update the file table"
                )
            if not planned and not exists:
                problems.append(
                    "the README lists " + directory + " as committed, but the "
                    + "directory does not exist in the tree"
                )
        if (tick + directory + "/" + tick) in done_section and not exists:
            problems.append(
                "docs/METHODS.md: its status list names " + directory
                + ", but the directory does not exist in the tree"
            )
    return problems


def check_issue_map(root: Path) -> list:
    """Verify that the issues the documentation points at really exist.

    The check needs a GitHub token and is skipped without one. It is also
    skipped when the API cannot be reached or refuses further requests, for
    the same reason: a skipped check is reported as skipped rather than as
    a pass.

    Args:
        root: The repository root.

    Returns:
        A list of problems, or None when the check could not run.
    """
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repository = os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPOSITORY)
    if not token:
        return None

    numbers = set()
    for name in markdown_files(root):
        numbers |= set(
            int(number) for number in ISSUE_PATTERN.findall(read_text(root, name))
        )
    if not numbers:
        return ["the documentation references no issue, so the issue map is empty"]

    problems = []
    for number in sorted(numbers):
        url = (
            "https://api.github.com/repos/" + repository + "/issues/" + str(number)
        )
        body = _github_response(url, token)
        if body == "missing":
            problems.append(
                "issue #" + str(number) + ", which the documentation "
                + "references, does not exist in " + repository
            )
        elif body == "refused":
            # The API is refusing further requests, so the check has verified
            # nothing; report it as skipped rather than as a pass.
            return None
        elif body == "unreachable":
            # The API could not be reached at all, so the check has verified
            # nothing; report it as skipped rather than as a pass.
            return None
        elif body.startswith("error"):
            problems.append(
                "issue #" + str(number) + " could not be checked: " + body
            )
    return problems


def _ssl_contexts() -> list:
    """Return the SSL contexts to try, most trustworthy first.

    The sandbox this repository is developed in terminates TLS with a gateway
    whose certificate is signed by a local certificate authority, so that
    authority is preferred where it is present. A runner outside the sandbox
    has no such file, and asking for it by name would abort the check
    rather than fall back to the system trust store.

    Returns:
        The list of contexts to try in order.
    """
    contexts = [ssl.create_default_context()]
    local_ca = Path("/etc/ssl/certs/agent-identity/sandbox-gateway-ca.crt")
    if local_ca.exists():
        contexts.insert(0, ssl.create_default_context(cafile=str(local_ca)))
    return contexts


def _github_response(url: str, token: str):
    """Return the body of a GitHub API request.

    Args:
        url: The API URL to request.
        token: The token to authenticate with.

    Returns:
        The decoded body, or a marker string for a missing or refused issue.
    """
    request = urllib.request.Request(
        url, headers={"Authorization": "Bearer " + token}
    )
    contexts = _ssl_contexts()
    for context in contexts:
        try:
            with urllib.request.urlopen(request, context=context, timeout=30) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            # HTTPError is a subclass of URLError, so it is caught first.
            if error.code == 404:
                return "missing"
            if error.code in (403, 429):
                return "refused"
            return "error " + str(error.code)
        except (ssl.SSLError, urllib.error.URLError):
            # This trust store rejected the certificate, so the next context
            # gets its turn. urllib reports the handshake failure as a
            # URLError wrapping the SSL error, not as an SSL error itself.
            continue
    return "unreachable"


CHECKS = (
    ("links", check_links),
    ("issue-links", check_issue_links),
    ("figure", check_figures),
    ("caption-stages", check_caption_stages),
    ("numbering", check_numbering),
    ("paper-one-facts", check_paper_one_facts),
    ("worked-examples", check_worked_examples),
    ("code-claim", check_code_claim),
    ("issue-map", check_issue_map),
)


def run_checks(root: Path, names=None) -> list:
    """Run the named checks against a repository tree.

    Args:
        root: The repository root.
        names: The names of the checks to run. Defaults to all of them.

    Returns:
        A list of (name, problems) pairs, where problems is None for a
        check that could not run.
    """
    results = []
    for name, function in CHECKS:
        if names is not None and name not in names:
            continue
        results.append((name, function(root)))
    return results


def main(argv: list) -> int:
    """Run the checks and report the result.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        0 when every check passed, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        metavar="CHECK",
        help="run only the named check; may be given more than once",
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="CHECK",
        help="skip the named check; may be given more than once",
    )
    parser.add_argument(
        "--require",
        action="store_true",
        help=(
            "exit non-zero when a selected check could not run, so that a "
            "run which verified nothing cannot be mistaken for a clean run"
        ),
    )
    args = parser.parse_args(argv)

    known = set(name for name, _ in CHECKS)
    for requested in args.only + args.skip:
        if requested not in known:
            parser.error(
                "unknown check " + chr(39) + requested + chr(39)
                + "; known checks: " + str(sorted(known))
            )

    names = None
    if args.only:
        names = set(args.only)
    if args.skip:
        names = (names or set(known)) - set(args.skip)

    results = run_checks(REPO_ROOT, names)
    failed = 0
    skipped = 0
    for name, problems in results:
        if problems is None:
            skipped += 1
            print("SKIP " + name + ": the check could not run")
            continue
        if problems:
            failed += 1
            print("FAIL " + name)
            for problem in problems:
                print("  - " + problem)
        else:
            print("PASS " + name)
    if failed:
        print(chr(10) + str(failed) + " check(s) failed")
        return 1
    if skipped:
        print(
            chr(10) + "all checks that ran passed, and " + str(skipped)
            + " check(s) could not run"
        )
        if args.require:
            return 2
        return 0
    print(chr(10) + "all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
