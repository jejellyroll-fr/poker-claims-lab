"""Print the prespecified polar benchmark as JSON."""
import json
from poker_claims_lab.polar_benchmark import run

if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
