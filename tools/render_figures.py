"""Render the two Paper 3 figures and verify the tracked copies.

Each figure has a single source of truth: a table of nodes, a table of edges,
and the list of stages the figure has to show. This module derives from that
table both the rendered SVG and the canonical Mermaid source, so the picture
in the documentation and the editable Mermaid cannot drift apart. The renderer
uses only the standard library and emits a deterministic byte stream, which is
what makes the check mode meaningful: a tracked figure must be byte-identical
to a fresh rendering.

The two figures are:

* 01-concept-schematic.svg - the Paper 3 pipeline: train on mouse VISp
  wiring, move the model under the three transfer regimes of decision D2,
  score it in the generalization matrix of decision D1, and read the result
  back as the negative-transfer map of decision D4.
* 02-data-collection.svg - the data workflow: how the MICrONS and the
  FlyWire datasets are turned into comparable graph datasets.

Usage::

    python tools/render_figures.py            # write the tracked figures
    python tools/render_figures.py --check    # verify the tracked copies
"""

import argparse
import sys
import xml.etree.ElementTree
from pathlib import Path

NL = chr(10)

REPO_ROOT = Path(__file__).resolve().parents[1]

# The pipeline figure. Each node carries its shape and the lines of its
# label; its position is (column, row) in the layout below.
CONCEPT_NODES = {
    "T": ("input", ("Train on mouse VISp wiring", "Paper 1 GNN + labels")),
    "Z": ("model", ("Zero-shot:", "apply untouched")),
    "A": ("model", ("Feature alignment:", "shared motif language")),
    "F": ("model", ("Fine-tune:", "few new labels")),
    "M": ("model", ("Generalization matrix", "held-out R² per train×test pair")),
    "G": ("note", ("Transfer gap =", "R²(source→source)", "− R²(source→target)")),
    "FL": ("output", ("Fly visual system", "FlyWire labels")),
    "NT": ("output", ("Negative-transfer map:", "where the rule fails")),
}

CONCEPT_EDGES = (
    ("T", "Z"),
    ("T", "A"),
    ("T", "F"),
    ("Z", "M"),
    ("A", "M"),
    ("F", "M"),
    ("G", "M"),
    ("M", "FL"),
    ("M", "NT"),
)

# The stages the pipeline figure has to show. Every phrase is a substring of
# one node's label and has to appear in the caption as well.
CONCEPT_STAGES = (
    "mouse VISp wiring",
    "zero-shot",
    "feature alignment",
    "fine-tune",
    "generalization matrix",
    "fly visual system",
    "negative-transfer map",
    "transfer gap",
)

# The data-workflow figure. The MICrONS side carries the function data
# measured in vivo in the same mice, and the FlyWire side carries the noisy
# literature labels of decision D4; the two are written in a shared feature
# format so that they are comparable.
DATA_NODES = {
    "MS": ("input", ("volumetric EM volume", "of mouse visual cortex",
                     "VISp / VISlm / VISal / VISrl")),
    "MF": ("input", ("Measured function data", "co-registered two-photon, ~75k neurons")),
    "MW": ("model", ("Mouse wiring graph",)),
    "FS": ("input", ("FlyWire whole-brain connectome", "~139k neurons, 54.5M synapses")),
    "FL": ("input", ("Noisy literature cell-type labels", "not co-registered with imaging")),
    "FW": ("model", ("Fly wiring graph",)),
    "OUT": ("output", ("Shared feature format", "comparable graph datasets")),
}

DATA_EDGES = (
    ("MS", "MW"),
    ("MF", "MW"),
    ("MW", "OUT"),
    ("FS", "FW"),
    ("FL", "FW"),
    ("FW", "OUT"),
)

# The stages the data-workflow figure has to show.
DATA_STAGES = (
    "volumetric EM volume",
    "measured function data",
    "mouse wiring graph",
    "FlyWire whole-brain connectome",
    "literature cell-type labels",
    "fly wiring graph",
    "shared feature format",
    "comparable graph datasets",
)

# The figures, with the document that embeds each canonical Mermaid source.
FIGURES = (
    {
        "name": "concept",
        "path": Path("docs") / "figures" / "01-concept-schematic.svg",
        "nodes": CONCEPT_NODES,
        "edges": CONCEPT_EDGES,
        "stages": CONCEPT_STAGES,
        "columns": (
            (("T",), (1,), "Source wiring"),
            (("Z", "A", "F"), (0, 1, 2), "Three transfer regimes (D2)"),
            (("M", "G"), (1, 2), "Generalization matrix (D1)"),
            (("FL", "NT"), (0, 1), "Cross-species and failure map (D4)"),
        ),
        "title": "Paper 3 concept pipeline: does the wiring rule travel?",
        "desc": (
            "A model is trained on mouse primary visual cortex wiring and then "
            "moved to other cortical areas and to the fly visual system under "
            "three transfer regimes: zero-shot, feature alignment, and "
            "fine-tuning. Every cell of the generalization matrix records a "
            "held-out R-squared score for one train-by-test pair, the transfer "
            "gap compares the score at the training area with the score at the "
            "target, and the negative-transfer map shows where the rule fails."
        ),
        "mermaid_documents": (Path("docs") / "figures" / "concept_figure.md",),
    },
    {
        "name": "data",
        "path": Path("docs") / "figures" / "02-data-collection.svg",
        "nodes": DATA_NODES,
        "edges": DATA_EDGES,
        "stages": DATA_STAGES,
        "columns": (
            (("MS", "MF"), (0, 1), "Mouse data"),
            (("FS", "FL"), (2, 3), "Fly data"),
            (("MW", "FW"), (0, 2), "Graph datasets"),
            (("OUT",), (1,), "Shared format"),
        ),
        "title": "Paper 3 data workflow: two datasets, one graph format",
        "desc": (
            "The volumetric electron-microscopy volume of mouse visual cortex "
            "and the function data measured in vivo in the same mice become a "
            "mouse wiring graph. The FlyWire whole-brain connectome and the "
            "noisy literature cell-type labels for the fly become a fly wiring "
            "graph. Both are written in a shared feature format, so the two "
            "datasets are comparable graph datasets for transfer evaluation."
        ),
        "mermaid_documents": (
            Path("docs") / "figures" / "data_collection_figure.md",
        ),
    },
)

FONT_SIZE = 13
TITLE_SIZE = 16
HEADING_SIZE = 12
LINE_HEIGHT = 19
CHAR_WIDTH_RATIO = 0.60  # Conservative width of one character per font size.
PAD_X = 14
PAD_Y = 15
COLUMN_GAP = 56
ROW_GAP = 26
MARGIN = 26
TITLE_BAND = 58
HEADING_BAND = 26

# Presentation attributes rather than a stylesheet, so the figures render the
# same way in a browser, in a Markdown preview, and in a PDF conversion.
STYLES = {
    "input": ("#eef2f7", "#5b6b7f"),
    "model": ("#e7f0f8", "#3f6ea5"),
    "output": ("#eaf4ec", "#3f7d52"),
    "note": ("#fdf3e0", "#b07d2b"),
}
TEXT_COLOR = "#1f2933"
EDGE_COLOR = "#5b6b7f"
FONT_FAMILY = "Helvetica, Arial, sans-serif"


def canonical_mermaid(figure: dict) -> str:
    """Return the canonical Mermaid source of one figure.

    Every node is declared once and then referenced by its bare identifier, so
    the block stays readable and the declarations cannot contradict the edges.

    Args:
        figure: The figure description.

    Returns:
        The Mermaid block, without the surrounding code fence.
    """
    lines = ["flowchart LR"]
    for node_id, (_kind, label) in figure["nodes"].items():
        text = "<br/>".join(label)
        lines.append("    " + node_id + "[" + chr(34) + text + chr(34) + "]")
    for source, target in figure["edges"]:
        lines.append("    " + source + " --> " + target)
    return NL.join(lines)


def figure_text(figure: dict) -> str:
    """Return every piece of text the figure draws.

    Args:
        figure: The figure description.

    Returns:
        The text of the node labels.
    """
    parts = []
    for _kind, label in figure["nodes"].values():
        parts.append(" ".join(label))
    return " ".join(parts)


def _text_width(lines: tuple) -> float:
    """Return the estimated rendered width of the widest line.

    Args:
        lines: The text lines of a node label.

    Returns:
        The estimated width in user units.
    """
    return max(len(line) for line in lines) * FONT_SIZE * CHAR_WIDTH_RATIO


def _node_size(figure: dict, node_id: str) -> tuple:
    """Return the drawn size of a node.

    Args:
        figure: The figure description.
        node_id: Identifier of a node in that figure.

    Returns:
        A (width, height) pair in user units.
    """
    _kind, lines = figure["nodes"][node_id]
    width = _text_width(lines) + 2 * PAD_X
    height = len(lines) * LINE_HEIGHT + 2 * PAD_Y
    return width, height


def _fmt(value: float) -> str:
    """Format a coordinate without trailing zeros, so output stays stable.

    Args:
        value: The coordinate in user units.

    Returns:
        The formatted coordinate.
    """
    text = ("%.2f" % value).rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _layout(figure: dict) -> dict:
    """Compute the position and size of every node and the canvas.

    A node sits at a (column, row) pair. Every row is as tall as the tallest
    node in it, and every column as wide as the widest node in it, so the
    grid stays regular whichever figure is rendered.

    Args:
        figure: The figure description.

    Returns:
        A mapping with the canvas size and the per-node geometry.
    """
    nodes = figure["nodes"]
    sizes = {node_id: _node_size(figure, node_id) for node_id in nodes}

    rows = {}
    for _ids, row_ids, _heading in figure["columns"]:
        for row in row_ids:
            rows.setdefault(row, 0.0)
    for _ids, row_ids, _heading in figure["columns"]:
        for node_id, row in zip(_ids, row_ids):
            rows[row] = max(rows[row], sizes[node_id][1])

    row_tops = {}
    y = TITLE_BAND + HEADING_BAND
    for row in sorted(rows):
        row_tops[row] = y
        y += rows[row] + ROW_GAP
    content_bottom = y - ROW_GAP

    column_widths = []
    for ids, _row_ids, _heading in figure["columns"]:
        column_widths.append(max(sizes[node_id][0] for node_id in ids))

    column_lefts = []
    x = MARGIN
    for width in column_widths:
        column_lefts.append(x)
        x += width + COLUMN_GAP
    content_right = x - COLUMN_GAP

    boxes = {}
    for column, (ids, row_ids, _heading) in enumerate(figure["columns"]):
        centre_x = column_lefts[column] + column_widths[column] / 2.0
        for node_id, row in zip(ids, row_ids):
            width, height = sizes[node_id]
            boxes[node_id] = {
                "cx": centre_x,
                "cy": row_tops[row] + height / 2.0,
                "width": width,
                "height": height,
            }

    return {
        "boxes": boxes,
        "column_lefts": column_lefts,
        "column_widths": column_widths,
        "width": content_right + MARGIN,
        "height": content_bottom + MARGIN,
    }


def _anchor_offsets(figure: dict, layout: dict) -> dict:
    """Return the anchor point of every edge end on its box.

    Edges that leave or enter the same box are spread along that side, so
    they stay distinguishable instead of overlapping on one line.

    Args:
        figure: The figure description.
        layout: The computed layout.

    Returns:
        A mapping from (source, target) to the two anchor points.
    """
    boxes = layout["boxes"]
    offsets = {}
    for source, target in figure["edges"]:
        offsets[(source, target)] = None

    for side, index in (("exit", 0), ("entry", 1)):
        grouped = {}
        for edge in figure["edges"]:
            node_id = edge[index]
            grouped.setdefault(node_id, []).append(edge)
        for node_id, edges in grouped.items():
            box = boxes[node_id]
            count = len(edges)
            for position, edge in enumerate(edges):
                if count == 1:
                    fraction = 0.5
                else:
                    fraction = (position + 1.0) / (count + 1.0)
                if side == "exit":
                    point = (
                        box["cx"] + box["width"] / 2.0,
                        box["cy"] - box["height"] / 2.0
                        + fraction * box["height"],
                    )
                else:
                    point = (
                        box["cx"] - box["width"] / 2.0,
                        box["cy"] - box["height"] / 2.0
                        + fraction * box["height"],
                    )
                if offsets[edge] is None:
                    offsets[edge] = [None, None]
                offsets[edge][index] = point
    return offsets


def _edge_points(figure: dict, edge: tuple, layout: dict, anchors: dict) -> list:
    """Return the polyline routing one edge between two nodes.

    Args:
        figure: The figure description.
        edge: The edge as (source, target).
        layout: The computed layout.
        anchors: The anchor point of every edge end.

    Returns:
        A list of (x, y) points; the last point is the arrow tip.
    """
    source, target = edge
    boxes = layout["boxes"]
    src = boxes[source]
    dst = boxes[target]
    start, end = anchors[edge]

    if abs(src["cx"] - dst["cx"]) < 1:
        # The two nodes share a column, so the edge runs straight between
        # them: up from the note into the matrix, or down from it.
        if src["cy"] < dst["cy"]:
            return [
                (src["cx"], src["cy"] + src["height"] / 2.0),
                (dst["cx"], dst["cy"] - dst["height"] / 2.0),
            ]
        return [
            (src["cx"], src["cy"] - src["height"] / 2.0),
            (dst["cx"], dst["cy"] + dst["height"] / 2.0),
        ]

    middle_x = (start[0] + end[0]) / 2.0
    return [start, (middle_x, start[1]), (middle_x, end[1]), end]


def _escape(text: str) -> str:
    """Escape the characters that are special in XML text.

    Args:
        text: The text to escape.

    Returns:
        The escaped text.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _mermaid_blocks(text: str) -> list:
    """Return every fenced Mermaid block found in a document.

    Args:
        text: The document text.

    Returns:
        The list of block contents, without the fences.
    """
    fence = chr(96) * 3
    blocks = []
    lines = text.splitlines()
    position = 0
    while position < len(lines):
        if lines[position].strip() == fence + "mermaid":
            body = []
            position += 1
            while position < len(lines) and lines[position].strip() != fence:
                body.append(lines[position].rstrip())
                position += 1
            blocks.append(NL.join(body))
        position += 1
    return blocks


def render_svg(figure: dict) -> str:
    """Return the rendered SVG of one figure.

    Args:
        figure: The figure description.

    Returns:
        The SVG document as text.
    """
    nodes = figure["nodes"]
    layout = _layout(figure)
    boxes = layout["boxes"]
    anchors = _anchor_offsets(figure, layout)
    quote = chr(34)
    parts = [
        "<?xml version=" + quote + "1.0" + quote + " encoding=" + quote + "UTF-8"
        + quote + "?>",
        (
            "<svg xmlns=" + quote + "http://www.w3.org/2000/svg" + quote
            + " viewBox=" + quote + "0 0 " + _fmt(layout["width"])
            + " " + _fmt(layout["height"]) + quote
            + " width=" + quote + _fmt(layout["width"]) + quote
            + " height=" + quote + _fmt(layout["height"]) + quote
            + " role=" + quote + "img" + quote
            + " aria-labelledby=" + quote + "figure-title figure-desc" + quote
            + ">"
        ),
        "  <title id=" + quote + "figure-title" + quote + ">"
        + _escape(figure["title"]) + "</title>",
        (
            "  <desc id=" + quote + "figure-desc" + quote + ">"
            + _escape(figure["desc"]) + "</desc>"
        ),
        "  <defs>",
        (
            "    <marker id=" + quote + "arrowhead" + quote
            + " markerWidth=" + quote + "12" + quote
            + " markerHeight=" + quote + "10" + quote
            + " refX=" + quote + "10" + quote
            + " refY=" + quote + "5" + quote
            + " orient=" + quote + "auto" + quote
            + " markerUnits=" + quote + "userSpaceOnUse" + quote + ">"
        ),
        (
            "      <path d=" + quote + "M 0 0 L 12 5 L 0 10 z" + quote
            + " fill=" + quote + EDGE_COLOR + quote + "/>"
        ),
        "    </marker>",
        "  </defs>",
        (
            "  <rect x=" + quote + "0" + quote + " y=" + quote + "0" + quote
            + " width=" + quote + _fmt(layout["width"]) + quote
            + " height=" + quote + _fmt(layout["height"]) + quote
            + " fill=" + quote + "#ffffff" + quote + "/>"
        ),
        (
            "  <text x=" + quote + _fmt(MARGIN) + quote
            + " y=" + quote + _fmt(TITLE_SIZE + 8) + quote
            + " font-family=" + quote + FONT_FAMILY + quote
            + " font-size=" + quote + str(TITLE_SIZE) + quote
            + " font-weight=" + quote + "bold" + quote
            + " fill=" + quote + TEXT_COLOR + quote + ">"
            + _escape(figure["title"]) + "</text>"
        ),
    ]

    for column, (_ids, _row_ids, heading) in enumerate(figure["columns"]):
        centre_x = (
            layout["column_lefts"][column]
            + layout["column_widths"][column] / 2.0
        )
        parts.append(
            "  <text x=" + quote + _fmt(centre_x) + quote
            + " y=" + quote + _fmt(TITLE_BAND) + quote
            + " font-family=" + quote + FONT_FAMILY + quote
            + " font-size=" + quote + str(HEADING_SIZE) + quote
            + " fill=" + quote + TEXT_COLOR + quote
            + " text-anchor=" + quote + "middle" + quote + ">"
            + _escape(heading) + "</text>"
        )

    for edge in figure["edges"]:
        points = _edge_points(figure, edge, layout, anchors)
        path = " ".join(
            ("M" if position == 0 else "L") + " " + _fmt(px) + " " + _fmt(py)
            for position, (px, py) in enumerate(points)
        )
        parts.append(
            "  <path d=" + quote + path + quote + " fill=" + quote + "none"
            + quote + " stroke=" + quote + EDGE_COLOR + quote
            + " stroke-width=" + quote + "2" + quote
            + " marker-end=" + quote + "url(#arrowhead)" + quote + "/>"
        )

    for node_id, (kind, lines) in nodes.items():
        box = boxes[node_id]
        fill, stroke = STYLES[kind]
        parts.append(
            "  <rect x=" + quote + _fmt(box["cx"] - box["width"] / 2.0)
            + quote + " y=" + quote + _fmt(box["cy"] - box["height"] / 2.0)
            + quote + " width=" + quote + _fmt(box["width"]) + quote
            + " height=" + quote + _fmt(box["height"]) + quote
            + " rx=" + quote + "8" + quote
            + " fill=" + quote + fill + quote
            + " stroke=" + quote + stroke + quote
            + " stroke-width=" + quote + "2" + quote + "/>"
        )
        first_baseline = (
            box["cy"] - (len(lines) - 1) * LINE_HEIGHT / 2.0 + FONT_SIZE / 3.0
        )
        for position, line in enumerate(lines):
            parts.append(
                "  <text x=" + quote + _fmt(box["cx"]) + quote
                + " y=" + quote + _fmt(first_baseline + position * LINE_HEIGHT)
                + quote + " font-family=" + quote + FONT_FAMILY + quote
                + " font-size=" + quote + str(FONT_SIZE) + quote
                + " fill=" + quote + TEXT_COLOR + quote
                + " text-anchor=" + quote + "middle" + quote + ">"
                + _escape(line) + "</text>"
            )

    parts.append("</svg>")
    return NL.join(parts) + NL


def figure_problems(figure: dict, root: Path = None) -> list:
    """Return the ways in which a tracked figure and its source disagree.

    Args:
        figure: The figure description.
        root: The repository root to inspect. Defaults to the repository that
            contains this script.

    Returns:
        A list of human-readable problems; empty when everything matches.
    """
    root = Path(root) if root is not None else REPO_ROOT
    figure_path = root / figure["path"]
    problems = []

    if not figure_path.exists():
        problems.append("missing tracked figure: " + figure["path"].as_posix())
    else:
        tracked = figure_path.read_bytes()
        rendered = render_svg(figure).encode("utf-8")
        if tracked != rendered:
            problems.append(
                "tracked figure " + figure["path"].as_posix()
                + " differs from a fresh rendering; "
                + "run python tools/render_figures.py to update it"
            )

    expected = canonical_mermaid(figure)
    for relpath in figure["mermaid_documents"]:
        path = root / relpath
        if not path.exists():
            problems.append("missing document: " + relpath.as_posix())
            continue
        blocks = _mermaid_blocks(path.read_text(encoding="utf-8"))
        matches = [block for block in blocks if block.strip() == expected.strip()]
        if len(matches) != 1:
            problems.append(
                relpath.as_posix() + ": expected the canonical Mermaid block "
                + "exactly once, found " + str(len(matches))
                + " in " + str(len(blocks)) + " block(s)"
            )

    text = figure_text(figure).lower()
    for stage in figure["stages"]:
        if stage.lower() not in text:
            problems.append(
                "the figure does not show the stage " + chr(39) + stage + chr(39)
            )

    # A figure that is not well-formed XML does not render at all, and
    # the failure is silent: the browser shows an error page. Parsing the
    # rendered text is the only way to notice.
    try:
        xml.etree.ElementTree.fromstring(rendered.decode("utf-8"))
    except xml.etree.ElementTree.ParseError as error:
        problems.append(
            "the rendered figure is not well-formed XML: " + str(error)
        )
    return problems


def check(root: Path = None) -> int:
    """Verify every tracked figure and its embedded Mermaid sources.

    Args:
        root: The repository root to inspect. Defaults to the repository that
            contains this script.

    Returns:
        0 when every tracked copy matches, 1 otherwise.
    """
    problems = []
    for figure in FIGURES:
        problems.extend(figure_problems(figure, root))
    if problems:
        print("FAIL: a tracked figure is not in sync with its source")
        for problem in problems:
            print("  - " + problem)
        return 1

    print(
        "PASS: both tracked figures match a fresh rendering and their Mermaid "
        + "sources match the canonical pipelines"
    )
    return 0


def main(argv: list) -> int:
    """Run the renderer or the consistency check.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        The process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the tracked figures and Mermaid sources instead of writing",
    )
    args = parser.parse_args(argv)

    if args.check:
        return check()

    for figure in FIGURES:
        figure_path = REPO_ROOT / figure["path"]
        figure_path.parent.mkdir(parents=True, exist_ok=True)
        figure_path.write_text(render_svg(figure), encoding="utf-8")
        print("wrote " + figure["path"].as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
