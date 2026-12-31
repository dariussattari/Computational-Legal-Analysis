# Computational Legal Analysis

Applying the machinery behind large language models — embedding models, attention,
vector geometry — to questions in legal doctrine and national security law.

The aim is deliberately narrow. A model cannot say what the Constitution means. It can
say whether a particular reading of a case is unusual *within the case law*, and it can
do so on evidence that has no notion of partisan bias in it. Each study here is meant as
an additional data point alongside traditional legal research, not a replacement for it.

---

## Studies

| Study | Question | Finding | Status |
|---|---|---|---|
| [**Trump-Youngstown**](Trump-Youngstown/) — *A Selective Precedent?* | Did the majority in *Trump v. United States* (2024) use *Youngstown* more selectively than other Supreme Court majorities? | Yes. Across 20 divided presidential-power cases the majority leans to Jackson's three categories and the dissent to his structural warning (16 of 20, mean Δ = +6.3). *Trump* is the extreme at Δ = +24.4, rank 20 of 20. | Complete |
| [**Stellar-Wind**](Stellar-Wind/) — *A Single Point of Failure* | Did secrecy require that one lawyer be the Justice Department's whole legal review of the Stellar Wind program, or did the design of access? | The design of access. Of 17 documented corrections and objections, none came from the designated reviewer and 12 came from people with facts of their own. A reliability model shows why more lawyers sharing one account of the facts would not have been enough. | Complete |
| [**Privacy-Line**](Privacy-Line/) — *Which Side of* Smith *Survived?* | The Court has narrowed *Smith v. Maryland*'s third-party doctrine. Does the intelligence community's own framework for buying commercial data reason like *Smith*'s majority or its dissents? | Like the dissents. The Court's majorities sit in the middle (−0.3); the ODNI framework sits at −2.7, beside Justice Sotomayor's *Jones* concurrence, while its legal premise stays with the majority. The within-case Δ from the first study is null here, and is reported. | Complete |
| [**Crossfire-Hurricane**](Crossfire-Hurricane/) — *Many Reviewers, One Fact Source* | The Carter Page FISA applications had sixteen reviewers. Why did seventeen significant errors still reach the court? | 14 of the 17 errors could be caught only with the case team's own information, and every reviewer got the facts from the case team (β̂ = 0.82). Adding reviewers cannot push the miss rate below that floor. Corrects the Stellar-Wind study. | Complete |
| [**Torture-Memos**](Torture-Memos/) — *Did the Standard Change, or Only the Words?* | In 2004 OLC replaced its 2002 torture memorandum "in its entirety" and said no earlier conclusion would change. How are both true? | The replacement dropped the two Parts no approval had relied on (10% and 11% carried forward) and kept the statutory analysis (74% and 83%). 96% of the analysis that approved the techniques reappears in the 2005 memorandum. | Analysis complete; paper in draft |

The first study measures how a court uses its own precedent. The second and fourth
ask why a legal review failed, and the third and fifth carry the first study's method
across branches, to the executive's own legal writing.

---

## How a study is organised

Every study directory is self-contained and reproducible on its own. The layout is
described in [`docs/ADDING-A-STUDY.md`](docs/ADDING-A-STUDY.md); in short:

```
<Study-Name>/
  README.md          the paper itself, written for GitHub — prose, figures, headline numbers
  docs/METHOD.md     the formal model, full statistics, robustness checks, judgment calls
  docs/PROVENANCE.md what was tried in order, including the designs that failed
                     (the shorter studies fold both into their README)
  paper/             the manuscript as submitted, and any hand-made figures
  src/               all analysis code
  data/              primary sources where they are committed, and the hand-coded tables;
                     derived data is git-ignored
  out/               generated figures and write-ups
  Makefile           every step, in order — `make all` rebuilds from raw text
```

Read the study README first. It is the argument. Where a study has `docs/METHOD.md`,
that is where you go to check it, and `docs/PROVENANCE.md` is where you go to see what
it replaced.

---

## Method commitments

These hold across studies, and are the reason the results are worth reading:

- **Reproducible from raw text.** A `Makefile` rebuilds every number from the primary
  sources. Derived artefacts are git-ignored so the repository stays reviewable.
- **Public primary sources only.** Court opinions, Office of Legal Counsel memoranda
  and Inspector General reports — federal government works, not subject to copyright.
  Trump-Youngstown commits its sources. The other studies read them from a local
  folder and commit the hand-coded tables instead; each README says which documents
  are needed and what runs without them.
- **Permutation and bootstrap inference.** No asymptotic standard errors are claimed
  anywhere. Where a result depends on a hand-drawn partition, a placebo test asks
  whether a random partition would have done as well.
- **Null results are reported.** The designs that failed are documented alongside the
  one that worked, because the failures are what justify the final design.
- **Judgment calls are isolated and flagged.** Wherever a human decision enters, it
  lives in one file, is named in the README, and can be reversed by a reader who
  disagrees.
- **Measurement claims stay modest.** These methods show *which passages an opinion
  works with*. They do not show whether the opinion is right, and nothing here is
  presented as though they did.

---

## Citing this work

> Darius Sattari, *A Selective Precedent? Youngstown and Presidential Immunity*,
> Computational Legal Analysis (2026).
> https://github.com/dariussattari/Computational-Legal-Analysis

For another study, substitute the title at the top of its README.

---

## License

- **Code** — MIT. See [`LICENSE`](LICENSE).
- **Writing and figures** (the study READMEs, `docs/`, `paper/`, `out/`) — Creative
  Commons Attribution 4.0 International. See [`LICENSE-TEXT.md`](LICENSE-TEXT.md).
- **Court opinions** in `data/` are federal government works and are not subject to
  copyright. Third-party texts that a study scores (two in Privacy-Line) are not
  redistributed here.
