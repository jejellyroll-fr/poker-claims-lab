# Editorial policy

poker-claims-lab studies **ideas**, not the people who teach them. This page
explains what may and may not be published in this repository, and why.

## In one paragraph

A claim sheet tests a statement such as "a bet is pointless if the opponent
can call profitably". It does **not** say who taught that statement, where,
or how well. We write each claim as a neutral, stand-alone hypothesis and
test it with mathematics, simulations or data. We never rate a person, a
coaching business, a school or a content creator.

## Why

* **Ideas can be tested; reputations cannot.** A counter-example to a
  statement is reproducible. A judgement about a teacher is not, and it
  invites arguments about people instead of evidence.
* **Context gets lost.** A sentence taken from a two-hour video loses the
  caveats that came with it. Attacking a stripped-down quote is a straw man.
* **Fairness.** People who are named cannot answer inside this repository.

## What is allowed and what is not

```mermaid
flowchart TD
    A[Something you want to publish] --> B{Does it identify an educator,<br/>coach, school, channel or<br/>organisation as the source<br/>of a criticised idea?}
    B -- yes --> X[Do not publish it.<br/>Rewrite the idea as a<br/>neutral hypothesis]
    B -- no --> C{Is it a scientific citation,<br/>dataset or software<br/>dependency needed to<br/>verify the work?}
    C -- yes --> OK1[Publish it, with a full<br/>reference in docs/REFERENCES.md]
    C -- no --> D{Does it say an idea is<br/>'widely held' or 'what X<br/>teaches'?}
    D -- yes --> E{Is that statement itself<br/>backed by evidence?}
    E -- no --> X2[Remove the prevalence claim:<br/>just test the hypothesis]
    E -- yes --> OK2[Publish, with the evidence]
    D -- no --> OK3[Publish]
```

| ✅ allowed | ❌ not allowed |
| --- | --- |
| "Hypothesis: a bet is pointless when the opponent can call profitably." | "Coach X says a bet is pointless when…" |
| Citing a scientific paper, a theorem, a dataset or a software library | Names, handles, school or company names of the source of a criticised idea |
| "We test the strongest reasonable version of this statement." | "Everybody teaches this." (unless that itself is measured) |
| Neutral words: *the claim*, *the hypothesis*, *this statement* | Ratings, insults, guesses about motives ("they want to sell courses") |
| Working notes kept privately, outside the repository | Video links, timestamps, screenshots or quotes that identify a teacher |

### Scientific credit is not affected

This policy is about the **targets of criticism**. It does not remove normal
scholarly credit: papers, theorems, datasets and software that a result
relies on are cited in full ([REFERENCES.md](REFERENCES.md)). Licences and
data provenance stay documented.

### Hypotheses that were inspired by someone

If a hypothesis was inspired by a particular source, the sheet says so in
neutral terms and **without identifying it**, for example:

> This is an independently formulated hypothesis. It is not a quotation, and
> it is not an assessment of any particular speaker.

If the context of a source really is needed to understand a claim, keep
those notes **outside** the public repository, with restricted access, and
delete them when they are no longer needed.

## Strongest form, weaker forms and positive controls

Removing the context of a source can make a universal claim stronger than
what was reasonably meant, and a corpus that only collects refutations is a
selection rather than a survey. Four rules reduce that bias (issue #29):

* **Strongest reasonable form.** Test the strongest reading that a fair
  reader would defend, not the easiest one to break. The sheet records it in
  `strongest_form`, and the `quantifier` (universal, existential, prevalence,
  comparative, methodological) says what kind of statement it is.
* **Literal statement versus practical rule.** A counter-example to a
  literal universal sentence ("always", "never") does not, by itself, settle
  a practical rule of thumb or a claim about how often something happens. A
  prevalence claim needs data on the population it describes; a rule of
  thumb is judged against a pre-registered margin ([PROTOCOL](PROTOCOL.md),
  section 3).
* **What survives.** Every contradicted claim lists the weaker versions that
  survive in `weaker_forms`, or records that none were identified and why.
* **Supporting cases.** Each sheet states the conditions under which the
  hypothesis would hold and what evidence would change the outcome
  ("❓ Open questions"), and reviewers check that those cases were actually
  looked for rather than assumed absent.
* **Positive controls.** At least one proposition is included because it is
  *expected to hold*: GTO-002-a (an exact equilibrium is a pair of mutual
  best responses that guarantees the game value) is assessed by exactly the
  same rules as the refutations, and a test requires the corpus to keep at
  least one `supported` proposition backed by `proof`. Nothing forces a
  favourable conclusion: if a positive control failed, it would be reported
  as refuted.

Alternative formulations of a hypothesis are welcome through the
[claim issue form](../.github/ISSUE_TEMPLATE/propose-claim.yml); they must
keep the no-identification rule.

## Where the policy applies

Everywhere in public: claim sheets, docs, examples, code comments, issue
titles and bodies, pull requests, commit messages and review comments.

## Editorial review checklist

Automated checks (`tests/test_editorial.py`) catch obvious problems such as
links to video or social-media platforms, but they cannot recognise a name
or a paraphrased quote. Every pull request is therefore also checked by a
person, using this list:

- [ ] No name, handle, school, company or channel identifies the source of a criticised idea.
- [ ] No link, timestamp, screenshot or quote identifies a teaching source.
- [ ] The claim is written as a neutral, stand-alone hypothesis.
- [ ] No sentence says an idea is "common", "widely taught" or "what X says", unless that is itself backed by evidence.
- [ ] No rating of people or guess about motives; the language is neutral.
- [ ] Scientific citations, datasets and software dependencies that the work relies on are still credited.
- [ ] All assumptions, methods, evidence and limits stay visible to readers.
- [ ] The `quantifier` in the metadata matches the sentence that was tested.
- [ ] A contradicted universal claim lists the weaker versions that survive.
- [ ] Supporting cases were searched for, and what would change the outcome is stated.
- [ ] Positive controls are held to the same standard as the refutations.

The same list appears in the pull-request template.

## What editing cannot undo

Removing something from a file does **not** erase it everywhere:

```mermaid
flowchart LR
    E[You edit a file<br/>and push] --> F[The current version<br/>is clean]
    E -.-> G[Git history still holds<br/>the old version]
    E -.-> H[GitHub keeps edit history<br/>of issues and PR comments]
    E -.-> I[Caches, forks, clones and<br/>archives may hold copies]
```

So the safest rule is not to publish identifying material in the first
place. Rewriting the repository's history (for example with a force-push)
is a separate decision that needs explicit approval from the maintainer; it
is never done as part of a routine pull request.

## Audit

The public corpus (claim sheets, docs, README, examples, issue forms and the
open issues) was audited on 2026-12-05 when this policy was adopted. No
names, links, screenshots or attributed quotes of teaching sources were
found. Wordings that asserted how common an idea is ("strongest common
form", "claims that circulate in…") were replaced by neutral ones.
