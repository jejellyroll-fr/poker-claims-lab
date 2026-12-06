## What this changes

<!-- New claim, new evidence, verdict change, review, code... Link the related issue. -->

## Checklist

- [ ] `poker_claims_lab check` passes (`python -m poker_claims_lab check` if the environment's scripts directory is not on `PATH`)
- [ ] `python -m pytest` passes
- [ ] `python scripts/check_evidence.py` passes (new numbers declared in `results/manifest.toml`)
- [ ] Every number quoted in a sheet comes from a script in `examples/` or a test, and a test asserts it
- [ ] Every assumption the verdict depends on is listed in the sheet
- [ ] New references are checked against the publisher's record and added to `docs/REFERENCES.md`
- [ ] Edited Markdown is readable by a beginner: terms explained, a diagram or table where it helps

## Metadata ([protocol](https://github.com/jejellyroll-fr/poker-claims-lab/blob/main/docs/PROTOCOL.md), section 3)

- [ ] The four labels stay separate: `outcome`, `evidence_types`, `maturity`, `review`
- [ ] `quantifier`, `strongest_form` and `weaker_forms` describe the hypothesis honestly; a contradicted universal claim lists what survives
- [ ] `evidence_types` matches the evidence: a simulation is not a proof, a synthetic example is not empirical
- [ ] `evidence_types = ["empirical"]` only with real, out-of-sample data and `external_validity = "tested"`
- [ ] Every touched sheet has a row in [docs/REVIEW_LEDGER.md](https://github.com/jejellyroll-fr/poker-claims-lab/blob/main/docs/REVIEW_LEDGER.md)
- [ ] No sheet changed outcome without new or changed evidence (transitions are tested)

## Editorial review ([policy](https://github.com/jejellyroll-fr/poker-claims-lab/blob/main/docs/EDITORIAL_POLICY.md))

- [ ] No name, handle, school, company or channel identifies the source of a criticised idea
- [ ] No link, timestamp, screenshot or quote identifies a teaching source
- [ ] Claims are written as neutral, stand-alone hypotheses
- [ ] No "common", "widely taught" or "what X says" unless backed by evidence
- [ ] No rating of people or guess about motives; neutral language
- [ ] Scientific citations, datasets and software dependencies are still credited
- [ ] Assumptions, methods, evidence and limits stay visible
