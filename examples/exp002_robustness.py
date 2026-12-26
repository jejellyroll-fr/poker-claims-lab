"""Print the prespecified EXP-002 synthetic robustness study as JSON."""
import json
from poker_claims_lab.opponent_robustness import run_experiment

if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2, sort_keys=True))
