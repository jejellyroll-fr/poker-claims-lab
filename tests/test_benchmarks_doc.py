"""The charts in docs/BENCHMARKS.md must show the numbers of its table."""

import re

from poker_claims_lab.claims import repo_root

TEXT = (repo_root() / "docs" / "BENCHMARKS.md").read_text(encoding="utf-8")
LABELS = ["2k · 1", "2k · 2", "20k · 1", "20k · 2", "200k · 1", "200k · 2"]


def _table():
    """Rows of the results table, as columns of floats keyed by header."""
    lines = [line for line in TEXT.splitlines() if line.startswith("| 2") or line.startswith("| iterations | seed")]
    header = [cell.strip() for cell in lines[0].strip("|").split("|")]
    rows = [[cell.strip().replace(",", "") for cell in line.strip("|").split("|")] for line in lines[1:]]
    return {name: [float(row[i]) for row in rows] for i, name in enumerate(header)}


def _charts():
    """Each xychart: its title, x-axis labels and data series."""
    charts = {}
    for block in re.findall(r"```mermaid\n(.*?)```", TEXT, re.S):
        if "xychart-beta" not in block:
            continue
        title = re.search(r'title "([^"]+)"', block).group(1)
        labels = re.findall(r'"([^"]+)"', re.search(r"x-axis .*", block).group(0))[1:]
        series = [[float(v) for v in values.split(",")] for values in re.findall(r"(?:line|bar) \[([^\]]+)\]", block)]
        charts[title] = (labels, series)
    return charts


TABLE, CHARTS = _table(), _charts()


def _chart(prefix):
    (match,) = [value for title, value in CHARTS.items() if title.startswith(prefix)]
    labels, series = match
    assert labels == LABELS
    return series


def test_the_table_has_the_six_runs():
    assert TABLE["iterations"] == [2000, 2000, 20000, 20000, 200000, 200000]
    assert TABLE["seed"] == [1, 2, 1, 2, 1, 2]


def test_reported_versus_exact():
    reported, exact = _chart("NashConv per run")
    assert reported == TABLE["reported, sampled BR"]
    assert exact == TABLE["exact NashConv (checker × 2)"]


def test_overstatement_ratios():
    (ratios,) = _chart("Default report divided")
    expected = [round(r / e, 1) for r, e in zip(TABLE["reported, sampled BR"], TABLE["exact NashConv (checker × 2)"])]
    assert ratios == expected


def test_exact_measurements():
    checker, br_exact = _chart("Exact NashConv")
    assert checker == TABLE["exact NashConv (checker × 2)"]
    assert br_exact == TABLE["reported, `--br-mode exact`"]
    assert max(abs(a - b) for a, b in zip(checker, br_exact)) <= 0.003  # as the text says


def test_strategies_and_equilibrium_lines():
    bluffs, bluff_eq = _chart("Bluff combos")
    calls, call_eq = _chart("Call frequency")
    assert bluffs == TABLE["bluff combos"] and bluff_eq == [1.5] * 6
    assert calls == TABLE["call"] and call_eq == [0.5] * 6


def test_flowchart_nodes_are_well_formed():
    """Every node id is followed by a bracketed label, not a bare quote."""
    for block in re.findall(r"```mermaid\n(.*?)```", TEXT, re.S):
        if "flowchart" in block:
            assert not re.search(r'\b[A-Z]\d*"', block), block
            assert "](" not in block, "a markdown link inside a mermaid block"
