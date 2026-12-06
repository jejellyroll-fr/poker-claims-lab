"""The authorised hand-history export contract, and nothing else.

The empirical claims (STAT-001, STAT-004, STAT-005, HEUR-001) need real
hands. This module is the only door those data may come through, and it
never touches them: it validates rows against the declared contract
([docs/DATA_CONTRACT.md](../docs/DATA_CONTRACT.md)) and converts them into
the shapes :mod:`poker_claims_lab.spots` and
:mod:`poker_claims_lab.noninferiority` consume.

Three rules are enforced here rather than documented and hoped for:

* **closed schema** -- an unknown column is an error, so a newer exporter
  cannot add a screen name to an otherwise valid file;
* **units are checked, not converted** -- a file in currency, or in chips per
  100 hands, is rejected instead of silently rescaled;
* **splits cannot leak** -- a ``session_id`` or ``board_family`` that appears
  in both the development and the hold-out split is rejected, because a
  heuristic tuned on a board family cannot then be tested on it.

The synthetic fixtures below exist so the pipeline can be exercised without
any real data. **No number produced from them is a measurement of real
players**, and no function here reads a file, a network or a database.
"""

from __future__ import annotations

import csv
import hashlib
import io
import math
import random
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, Sequence

#: Version of this contract. A change to the columns or their meanings bumps it.
CONTRACT_VERSION = "export-contract-v1"

#: Version of the spot taxonomy. Preregistrations name it explicitly.
TAXONOMY_VERSION = "spot-taxonomy-v1"

#: Fixed partition of decisions into spots. Every decision carries exactly one.
TAXONOMY = (
    "rfi_btn",
    "rfi_co",
    "rfi_sb",
    "vs_rfi_bb",
    "vs_rfi_ip",
    "3bet_pot_ip",
    "3bet_pot_oop",
    "srp_ip_flop",
    "srp_oop_flop",
    "srp_turn",
    "srp_river",
    "multiway_flop",
)

STREETS = ("preflop", "flop", "turn", "river")
ACTIONS = ("fold", "check", "call", "bet", "raise")
SPLITS = ("development", "holdout")
REFERENCE_POLICIES = ("equilibrium-v1", "population-v1")
TEXTURES = ("dry", "wet", "none")

#: Smallest cell that may be published (decisions), and smallest cluster count.
MIN_CELL = 20
MIN_CLUSTERS = 5

#: Column-name fragments that must never appear in an export.
BANNED_FRAGMENTS = (
    "name", "alias", "screen", "nick", "login", "account", "email", "mail",
    "address", "phone", "avatar", "photo", "ip", "location", "country",
)
#: Substrings that are legitimate despite the list above.
BANNED_ALLOWED = ("filename", "nickname_free")


class ContractError(ValueError):
    """An export does not satisfy the contract. ``problems`` lists every one."""

    def __init__(self, problems: Sequence[str]):
        self.problems = list(problems)
        super().__init__(f"{len(self.problems)} contract violation(s): " + "; ".join(self.problems[:5]))


@dataclass(frozen=True)
class Column:
    """One declared column: its name, its kind, its units and its meaning."""

    name: str
    kind: str
    units: str
    description: str


COLUMNS: tuple[Column, ...] = (
    Column("decision_id", "string", "-", "unique opaque decision key (1-64 chars, no personal data)"),
    Column("hand_id", "opaque_id", "-", "hashed hand identifier"),
    Column("session_id", "opaque_id", "-", "hashed session; the default independent cluster"),
    Column("player_id", "opaque_id", "-", "hashed player identifier"),
    Column("played_at", "datetime", "UTC", "ISO-8601 timestamp with timezone"),
    Column("stake", "stake", "-", "NL50, PLO100 or 0.5/1"),
    Column("n_players", "int", "players", "2-9"),
    Column("street", "enum", "-", "preflop | flop | turn | river"),
    Column("spot_class", "taxonomy", "-", "one label of spot-taxonomy-v1"),
    Column("taxonomy_version", "taxonomy_version", "-", "must be spot-taxonomy-v1"),
    Column("action_taken", "enum", "-", "fold | check | call | bet | raise"),
    Column("pot_bb", "float", "bb", "pot before the decision, > 0"),
    Column("stack_bb", "float", "bb", "effective stack behind, > 0"),
    Column("rake_bb", "float", "bb", "rake taken, >= 0 and < pot"),
    Column("ev_loss_bb", "float", "bb per decision", "signed; positive = the player lost EV"),
    Column("reference_policy", "policy", "-", "equilibrium-v1 | population-v1"),
    Column("board_family", "label", "-", "suit-canonical board family, 1-32 chars [A-Za-z0-9_-]"),
    Column("board_texture", "texture", "-", "dry | wet | none (preflop)"),
    Column("split", "split", "-", "development | holdout, fixed before analysis"),
    Column("volume_hands", "volume", "hands", "hands played by that player in the window"),
)

COLUMN_NAMES = tuple(c.name for c in COLUMNS)
KINDS = {c.name: c.kind for c in COLUMNS}

_OPAQUE = re.compile(r"^[0-9a-f]{16,64}$")
_LABEL = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
_STAKE = re.compile(r"^(?:NL|PLO|PLO5|PLO6)\d{1,5}$|^\d+(?:\.\d+)?/\d+(?:\.\d+)?$")
_DECISION_ID = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")


@dataclass(frozen=True)
class Decision:
    """One validated decision, in the units of the contract."""

    decision_id: str
    hand_id: str
    session_id: str
    player_id: str
    played_at: datetime
    stake: str
    n_players: int
    street: str
    spot_class: str
    taxonomy_version: str
    action_taken: str
    pot_bb: float
    stack_bb: float
    rake_bb: float
    ev_loss_bb: float
    reference_policy: str
    board_family: str
    board_texture: str
    split: str
    volume_hands: int


def _enum(name: str, allowed: Iterable[str]):
    def check(value: str, where: str) -> list[str]:
        return [] if value in allowed else [f"{where}: {name} {value!r} not in {list(allowed)}"]

    return check


def _check_value(column: Column, raw) -> tuple[object, list[str]]:
    """Convert one cell, returning the typed value and any problem."""
    if isinstance(raw, str) and raw.strip() == "":
        return None, [f"{column.name} is empty (missing values are omitted rows, not blanks)"]
    try:
        if column.kind == "opaque_id":
            text = str(raw)
            if not _OPAQUE.match(text):
                return None, [f"{column.name} {text!r} is not an opaque 16-64 char lowercase-hex hash"]
            return text, []
        if column.kind == "string":
            text = str(raw)
            if not _DECISION_ID.match(text):
                return None, [f"{column.name} {text!r} must be 1-64 chars of [A-Za-z0-9_.:-]"]
            return text, []
        if column.kind == "datetime":
            text = str(raw).replace("Z", "+00:00")
            value = datetime.fromisoformat(text)
            if value.tzinfo is None:
                return None, [f"{column.name} {raw!r} has no timezone; the contract is UTC"]
            return value.astimezone(timezone.utc), []
        if column.kind in ("int", "volume"):
            if isinstance(raw, bool) or not re.match(r"^\d+$", str(raw).strip()):
                return None, [f"{column.name} {raw!r} is not a non-negative integer"]
            value = int(str(raw).strip())
            if column.kind == "int" and not 2 <= value <= 9:
                return None, [f"n_players {value!r} must be between 2 and 9"]
            return value, []
        if column.kind == "float":
            value = float(raw)
            if not math.isfinite(value):
                return None, [f"{column.name} {raw!r} is not finite"]
            return value, []
        if column.kind == "stake":
            text = str(raw)
            if not _STAKE.match(text):
                return None, [f"stake {text!r} must look like NL50, PLO100 or 0.5/1"]
            return text, []
        if column.kind == "label":
            text = str(raw)
            if not _LABEL.match(text):
                return None, [f"{column.name} {text!r} must be 1-32 chars of [A-Za-z0-9_-]"]
            return text, []
        if column.kind == "taxonomy":
            return str(raw), _enum("spot_class", TAXONOMY)(str(raw), column.name)
        if column.kind == "taxonomy_version":
            return str(raw), _enum("taxonomy_version", (TAXONOMY_VERSION,))(str(raw), column.name)
        if column.kind == "enum":
            name = {"street": "street", "action_taken": "action"}.get(column.name, column.name)
            return str(raw), _enum(name, STREETS if column.name == "street" else ACTIONS)(str(raw), column.name)
        if column.kind == "split":
            return str(raw), _enum("split", SPLITS)(str(raw), column.name)
        if column.kind == "policy":
            return str(raw), _enum("reference_policy", REFERENCE_POLICIES)(str(raw), column.name)
        if column.kind == "texture":
            return str(raw), _enum("board_texture", TEXTURES)(str(raw), column.name)
    except (TypeError, ValueError) as exc:  # a float() or datetime() failure
        return None, [f"{column.name} {raw!r} is not valid: {exc}"]
    return raw, [f"{column.name}: unknown contract kind {column.kind!r}"]


def _header_problems(rows: Sequence[dict]) -> list[str]:
    problems: list[str] = []
    present = set().union(*(set(r) for r in rows))
    missing = [name for name in COLUMN_NAMES if name not in present]
    if missing:
        problems.append(f"missing columns: {', '.join(missing)}")
    unknown = sorted(present - set(COLUMN_NAMES))
    for name in unknown:
        problems.append(f"unknown column {name!r}: the contract is a closed set, extra fields may leak personal data")
    for name in sorted(present):
        low = name.lower()
        if any(frag in low for frag in BANNED_FRAGMENTS) and low not in BANNED_ALLOWED:
            problems.append(f"column {name!r} is not permitted: it may identify a person")
    return problems


def validate_rows(rows: Sequence[dict], window: tuple[datetime, datetime] | None = None) -> list[str]:
    """Every contract violation in ``rows``; an empty list means the export is valid."""
    if not rows:
        return ["the export has no rows"]
    problems = _header_problems(rows)
    if problems:
        return problems

    seen_decisions: dict[str, int] = {}
    session_split: dict[str, str] = {}
    family_split: dict[str, str] = {}
    player_split: dict[str, set[str]] = {}
    for index, row in enumerate(rows, start=1):
        where = f"row {index}"
        typed: dict[str, object] = {}
        for column in COLUMNS:
            value, cell_problems = _check_value(column, row.get(column.name))
            problems.extend(f"{where}: {p}" for p in cell_problems)
            typed[column.name] = value
        if any(typed.get(c.name) is None for c in COLUMNS):
            continue
        where = f"row {index} ({typed['decision_id']})"

        decision_id = typed["decision_id"]
        if decision_id in seen_decisions:
            problems.append(f"{where}: duplicate decision_id (first seen at row {seen_decisions[decision_id]})")
        seen_decisions[decision_id] = index

        pot, rake, stack = typed["pot_bb"], typed["rake_bb"], typed["stack_bb"]
        if pot <= 0:
            problems.append(f"{where}: pot_bb must be positive, got {pot}")
        if stack <= 0:
            problems.append(f"{where}: stack_bb must be positive, got {stack}")
        if rake < 0:
            problems.append(f"{where}: rake_bb must be >= 0, got {rake}")
        if rake >= pot:
            problems.append(f"{where}: rake_bb {rake} cannot reach the pot {pot}")

        if window is not None:
            start, end = window
            if not start <= typed["played_at"] <= end:
                problems.append(f"{where}: played_at {typed['played_at'].isoformat()} outside the declared window")

        split = typed["split"]
        for field_name, registry in (("session_id", session_split), ("board_family", family_split)):
            key = typed[field_name]
            previous = registry.setdefault(key, split)
            if previous != split:
                problems.append(
                    f"{where}: {field_name} {key!r} appears in both {previous} and {split} splits (leakage)"
                )
        player_split.setdefault(typed["player_id"], set()).add(split)

    families = sorted({row.get("board_family") for row in rows if row.get("board_family")})
    if families and len(families) < MIN_CLUSTERS:
        problems.append(f"only {len(families)} board families: at least {MIN_CLUSTERS} are needed for a cluster bound")
    sessions = sorted({row.get("session_id") for row in rows if row.get("session_id")})
    if sessions and len(sessions) < MIN_CLUSTERS:
        problems.append(f"only {len(sessions)} sessions: at least {MIN_CLUSTERS} clusters are needed")
    return problems


def leak_warnings(rows: Sequence[dict]) -> list[str]:
    """Dependencies the contract tolerates but the analysis must declare.

    A player who appears in both splits is allowed only with disjoint
    sessions; the analysis must then cluster by player. The contract cannot
    forbid it (players do play in both periods) but nothing may hide it.
    """
    players: dict[str, set[str]] = {}
    for row in rows:
        players.setdefault(str(row.get("player_id")), set()).add(str(row.get("split")))
    return [
        f"player {pid} appears in both splits: cluster by player, and keep their sessions disjoint"
        for pid, splits in sorted(players.items())
        if len(splits) > 1
    ]


def parse_rows(rows: Sequence[dict], window: tuple[datetime, datetime] | None = None) -> list[Decision]:
    """Validate and convert ``rows``; raise :class:`ContractError` if anything is wrong."""
    problems = validate_rows(rows, window)
    if problems:
        raise ContractError(problems)
    return [Decision(**row) for row in _typed(rows)]


def _typed(rows: Sequence[dict]) -> list[dict]:
    out = []
    for row in rows:
        typed = {}
        for column in COLUMNS:
            value, _ = _check_value(column, row[column.name])
            typed[column.name] = value
        out.append(typed)
    return out


def load_csv(text: str) -> list[dict]:
    """Rows from a contract CSV: the caller reads the file, this module never does."""
    reader = csv.DictReader(io.StringIO(text))
    return [dict(row) for row in reader]


# --- Conversion for the statistics modules ---------------------------------


def split_rows(rows: Sequence[dict]) -> dict[str, list[dict]]:
    """Rows per split, refusing an export with a missing or unknown split label."""
    out: dict[str, list[dict]] = {name: [] for name in SPLITS}
    for row in rows:
        split = row.get("split")
        if split not in SPLITS:
            raise ContractError([f"split {split!r} not in {list(SPLITS)}"])
        out[split].append(row)
    if not out["development"] or not out["holdout"]:
        raise ContractError(["both splits must be non-empty"])
    return out


def to_concentration_records(rows: Sequence[dict], split: str | None = None) -> list[tuple[str, str, float]]:
    """``(cluster, stratum, contribution)`` triples for ``spots.cluster_bootstrap_top_share``.

    The contribution is the signed EV contribution ``-ev_loss_bb`` in bb, the
    cluster is the session (the independent unit), the stratum the spot class.
    """
    selected = [r for r in rows if split is None or r.get("split") == split]
    return [(r["session_id"], r["spot_class"], -float(r["ev_loss_bb"])) for r in selected]


def to_loss_clusters(rows: Sequence[dict], split: str | None = None) -> tuple[list[float], list[str]]:
    """Per-decision losses and their session clusters, for ``noninferiority.summarise``."""
    selected = [r for r in rows if split is None or r.get("split") == split]
    return [float(r["ev_loss_bb"]) for r in selected], [str(r["session_id"]) for r in selected]


def paired_cells(
    rows: Sequence[dict], spot_class: str = "srp_ip_flop"
) -> tuple[list[float], list[float], list[str]]:
    """Per-cell means for a paired design: development, hold-out and the cluster.

    A cell is ``(spot_class, street, board_texture)`` -- features the heuristic
    may use. Cells are compared only when both splits contain them, so the
    difference of means is a genuine pair. Board families never cross splits,
    so the pairing is on texture, not on the same boards.
    """
    cells: dict[tuple[str, str, str], dict[str, list[float]]] = {}
    family: dict[tuple[str, str, str], str] = {}
    for row in rows:
        if row["spot_class"] != spot_class:
            continue
        key = (row["spot_class"], row["street"], row["board_texture"])
        cells.setdefault(key, {"development": [], "holdout": []})[row["split"]].append(float(row["ev_loss_bb"]))
        family[key] = row["board_family"]
    development, holdout, clusters = [], [], []
    for key in sorted(cells):
        dev, hold = cells[key]["development"], cells[key]["holdout"]
        if not dev or not hold:
            continue
        development.append(sum(dev) / len(dev))
        holdout.append(sum(hold) / len(hold))
        clusters.append(family[key])
    if not development:
        raise ValueError(f"no {spot_class!r} cell appears in both splits: the paired design has no pairs")
    return development, holdout, clusters


# --- Synthetic fixtures (never real data) ----------------------------------


def _hash(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()[:24]


def synthetic_export(
    seed: int = 7,
    sessions: int = 40,
    decisions_per_session: int = 25,
    players: int = 8,
    start: datetime = datetime(2026, 1, 1, tzinfo=timezone.utc),
) -> list[dict]:
    """A valid, obviously synthetic export: no real player, hand or session.

    Sessions are ordered: the first half is the development split, the second
    the hold-out split, and each split uses its own board families and
    texture mix. ``ev_loss_bb`` is drawn around a per-spot mean so the
    concentration helpers have something structured to measure -- an artifact
    of the generator, not a finding.
    """
    if sessions < 2 * MIN_CLUSTERS or decisions_per_session < 1 or players < 2:
        raise ValueError(f"need at least {2 * MIN_CLUSTERS} sessions, 1 decision per session and 2 players")
    rng = random.Random(seed)
    families = {
        "development": [f"dev-family-{i}" for i in range(1, MIN_CLUSTERS + 3)],
        "holdout": [f"hold-family-{i}" for i in range(1, MIN_CLUSTERS + 3)],
    }
    spot_means = {spot: 0.05 * (i % 4) for i, spot in enumerate(TAXONOMY)}
    player_ids = [_hash(f"player-{i}") for i in range(players)]
    half = sessions // 2
    rows: list[dict] = []
    index = 0
    for session_index in range(sessions):
        split = "development" if session_index < half else "holdout"
        session = _hash(f"session-{seed}-{session_index}")
        family_pool = families[split]
        family = family_pool[session_index % len(family_pool)]
        texture = "none" if session_index % 3 == 0 else ("dry" if session_index % 2 else "wet")
        for k in range(decisions_per_session):
            index += 1
            spot = TAXONOMY[index % len(TAXONOMY)]
            pot = round(rng.uniform(3, 40), 2)
            rows.append(
                {
                    "decision_id": f"syn-{seed}-{index:06d}",
                    "hand_id": _hash(f"hand-{seed}-{session_index}-{k // 4}"),
                    "session_id": session,
                    "player_id": player_ids[index % players],
                    "played_at": (start + timedelta(hours=session_index * 6 + k)).isoformat(),
                    "stake": "NL50" if session_index % 2 else "NL100",
                    "n_players": 2 if session_index % 5 == 0 else 6,
                    "street": "preflop" if spot.startswith(("rfi", "vs_rfi", "3bet")) else ("flop" if "flop" in spot else ("turn" if "turn" in spot else "river")),
                    "spot_class": spot,
                    "taxonomy_version": TAXONOMY_VERSION,
                    "action_taken": ACTIONS[index % len(ACTIONS)],
                    "pot_bb": pot,
                    "stack_bb": 100.0,
                    "rake_bb": round(0.05 * pot, 3),
                    "ev_loss_bb": round(rng.gauss(spot_means[spot], 0.15), 4),
                    "reference_policy": "equilibrium-v1",
                    "board_family": family,
                    "board_texture": texture,
                    "split": split,
                    "volume_hands": 60_000 + 1000 * index % players,
                }
            )
    return rows


def synthetic_report(seed: int = 7) -> dict:
    """Run the whole pipeline on the synthetic fixture and label it synthetic.

    The report is a shape check of the machinery -- ``synthetic: True`` is part
    of the result because no number here describes a real player.
    """
    from . import noninferiority, spots

    rows = synthetic_export(seed=seed)
    problems = validate_rows(rows)
    if problems:
        raise ContractError(problems)
    decisions = len(rows)
    splits = split_rows(rows)

    concentration = spots.cluster_bootstrap_top_share(
        to_concentration_records(rows), resamples=400, confidence=0.9, seed=seed
    )
    development, holdout = to_loss_clusters(rows, "development"), to_loss_clusters(rows, "holdout")
    dev_summary = noninferiority.summarise(development[0], development[1])
    hold_summary = noninferiority.summarise(holdout[0], holdout[1])
    assessment = noninferiority.assess(dev_summary, hold_summary, margin=0.02, ceiling=0.5, alpha=0.025)
    return {
        "synthetic": True,
        "decisions": decisions,
        "splits": {name: len(value) for name, value in splits.items()},
        "top_share": concentration.estimate,
        "top_share_interval": concentration.interval,
        "top_share_status": concentration.status,
        "valid_fraction": round(concentration.valid_fraction, 3),
        "degradation": round(assessment.degradation, 4),
        "degradation_upper": round(assessment.upper, 4),
        "verdict": assessment.verdict,
    }
