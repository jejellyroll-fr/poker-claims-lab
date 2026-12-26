"""Print deterministic exact EXP-002 controls in BB per opportunity or root."""
import json
from fractions import Fraction

from poker_claims_lab import multistreet as m


def rational(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value).__name__)


def main():
    report = {
        "units": "incremental BB",
        "control": {str(f): m.analytical(f) for f in (Fraction(11, 20), Fraction(4, 5))},
        "modes": m.mode_results(),
        "private_signal": m.blocker_classes(),
        "public_classes": {
            name: {"value": value, "profile": profile}
            for name, reveal, folds in (
                ("A", True, (Fraction(4, 5), Fraction(4, 5))),
                ("B", True, (Fraction(2, 5), Fraction(9, 10))),
                ("hidden", False, (Fraction(2, 5), Fraction(9, 10))),
            )
            for value, profile in (m.class_result(reveal, folds),)
        },
        "published_outputs": m.published_outputs(),
    }
    print(json.dumps(report, default=rational, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
