# Contributing

Thank you for helping to turn poker claims into evidence.

## Ways to contribute

Each of these starts with an issue form ("New issue" on GitHub):

* **Review a sheet.** Re-run its evidence, check its assumptions and
  references, and report it with the *Review a sheet* form. A sheet
  becomes `reviewed` once someone other than its author has done this.
* **Challenge a verdict.** Use the *Challenge a verdict* form, with new
  evidence: a counter-example to a `counterexample` sheet's surviving claim,
  a model that breaks a `conditional` verdict's assumptions, data. A pull
  request with the evidence is even better.
* **Propose a claim.** Use the *Propose a claim* form, or go straight to a
  pull request: copy [docs/CLAIM_TEMPLATE.md](docs/CLAIM_TEMPLATE.md) to
  `claims/<ID>.md`, state the claim in its strongest common form, and add
  the evidence. `open` is a fine starting status.

## Rules for sheets

* Follow [docs/PROTOCOL.md](docs/PROTOCOL.md).
* Critique claims, not people. Cite sources as references, without
  attributing intent.
* Every number quoted in a sheet must come from a script in `examples/` or a
  test, and a test should assert it.
* State the assumptions the verdict depends on, including the convenient ones.

## Development

```bash
python -m pip install -e ".[dev]"
python -m poker_claims_lab check
python -m pytest
```

Code is standard-library Python 3.11+. Keep models small and readable: the
point is that anyone can audit them. Simulations must take a seed.

By contributing you agree that your contributions are licensed under the
Apache License 2.0.
