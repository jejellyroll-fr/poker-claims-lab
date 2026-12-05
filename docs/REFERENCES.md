# References

Keys used in the `references` field of claim sheets.

A sheet cites a reference by its short key (for example `nash1951`). The
table below turns each key into a full citation, so a reader can find the
original source. A key only gets into this table after its details have
been checked against the publisher's own record, not copied from another
bibliography:

```mermaid
flowchart LR
    S["A sheet wants<br/>to cite a source"] --> C{"Publisher record found?<br/>(Crossref for a DOI,<br/>official proceedings page)"}
    C -- "yes, details match" --> T["Add a row here<br/>and note the check date"]
    C -- "no, or inconsistent" --> X["Do not cite it;<br/>argue from a computation<br/>or another checked source"]
    T --> K["The sheet uses the key"]
```

| key | reference |
| --- | --- |
| `kuhn1950` | Kuhn, H. W. (1950). A simplified two-person poker. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games I* (Annals of Mathematics Studies 24, pp. 97–104). Princeton University Press. https://doi.org/10.1515/9781400881727-010 |
| `vonneumann1928` | von Neumann, J. (1928). Zur Theorie der Gesellschaftsspiele. *Mathematische Annalen*, 100(1), 295–320. https://doi.org/10.1007/BF01448847 |
| `nash1951` | Nash, J. (1951). Non-cooperative games. *Annals of Mathematics*, 54(2), 286–295. https://doi.org/10.2307/1969529 |
| `shoham2008` | Shoham, Y., & Leyton-Brown, K. (2008). *Multiagent Systems: Algorithmic, Game-Theoretic, and Logical Foundations*. Cambridge University Press. https://doi.org/10.1017/CBO9780511811654 |
| `zinkevich2007` | Zinkevich, M., Johanson, M., Bowling, M., & Piccione, C. (2007). Regret minimization in games with incomplete information. In J. Platt, D. Koller, Y. Singer & S. Roweis (Eds.), *Advances in Neural Information Processing Systems 20*. Curran Associates. https://proceedings.neurips.cc/paper_files/paper/2007/hash/08d98638c6fcd194a4b1e6992063e944-Abstract.html |
| `brown2019` | Brown, N., & Sandholm, T. (2019). Superhuman AI for multiplayer poker. *Science*, 365(6456), 885–890. https://doi.org/10.1126/science.aay2400 |
| `vanloon2015` | Potter van Loon, R. J. D., van den Assem, M. J., & van Dolder, D. (2015). Beyond chance? The persistence of performance in online poker. *PLOS ONE*, 10(3), e0115479. https://doi.org/10.1371/journal.pone.0115479 |
| `harville1973` | Harville, D. A. (1973). Assigning probabilities to the outcomes of multi-entry competitions. *Journal of the American Statistical Association*, 68(342), 312–316. https://doi.org/10.1080/01621459.1973.10482425 |

## Verification

Each entry was checked against the publisher's record on 2026-12-04:
Crossref metadata for every DOI, and the official NeurIPS proceedings page
for `zinkevich2007`, which has no DOI. The Kuhn chapter's DOI belongs to
the digital edition of the 1950 volume.

`vonneumann1928`, `nash1951` and `shoham2008` were added for GTO-002 and
checked the same way (Crossref metadata for their DOIs) on 2026-12-05.
Crossref lists the book's online publication date as December 2008.

A new reference must be checked the same way before a sheet cites it.
