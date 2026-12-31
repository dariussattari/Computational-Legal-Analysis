# Stellar Wind: A Single Point of Failure

**Darius Sattari**

> From October 2001 until May 2003 one Office of Legal Counsel deputy was the Justice
> Department's entire legal review of the Stellar Wind surveillance program. Did
> secrecy require a single reviewer, or did the design of access? Coding the Inspector
> General's account into four small tables shows that the corrections came from people
> who held facts of their own, and that none came from the designated reviewer. A
> simple reliability model says why adding lawyers who share one account of the facts
> would not have fixed it.

| | |
|---|---|
| Source | DOJ OIG, *Report on the President's Surveillance Program*, Vol. III, ch. 1–3 (pp. 1–97) |
| Authorizations in the window | 16 over 565 days (Oct. 4, 2001 – May 31, 2003) |
| Offices the program reached | 8; two were never read in, and each legal office waited about a month |
| Corrections, objections and read-in requests | 17, from 11 people |
| … from the designated legal reviewer | 0 |
| … from people with their own operational or documentary facts | 12 of 17 |
| Read-in requests | 5: four refused, one granted in part |
| Documented errors in the legal review | 8: four doctrinal, four factual |

```bash
make result    # both figures and every number above, from the committed tables
make check     # the one runnable check
```

---

## The question

A single point of failure is a part whose failure brings down the whole system.
Engineers find those points before the mission and add redundancy. The Attorney
General certified the first Authorization "as to form and legality" on the day he was
read in, before OLC had written an opinion on the program, and for the next twenty
months the legal analysis belonged to one deputy whose supervisor was never read in.
The Inspector General concluded that relying on one attorney kept the Department from
a thorough and factually accurate review. The report is also fair about the
circumstances: officials expected a second wave of attacks.

The question here is narrower. Access could have been broad, as narrow as the White
House chose, or a small group drawn from the offices the program would actually touch.
Which of those did secrecy require?

## The data

Chapters One through Three of the report became four hand-coded tables, each row with
a page cite:

| File | What it holds |
|---|---|
| [`data/authorizations.csv`](data/authorizations.csv) | The sixteen Authorizations signed in the window |
| [`data/offices.csv`](data/offices.csv) | Each office the program reached, when it reached it, and when anyone there was first read in |
| [`data/events.csv`](data/events.csv) | Every documented correction, objection and read-in request: who raised it, their access status, where their facts came from, and the outcome |
| [`data/errors.csv`](data/errors.csv) | Every documented error in the legal review, doctrinal or factual, and who flagged it |
| [`data/candidates.csv`](data/candidates.csv) | Sentences retrieved by the embedding model, kept for the record |

The embedding model from the [*Youngstown* study](../Trump-Youngstown/) served as a
second reader. `src/extract.py` embeds every sentence of the report and retrieves the
ones closest to a set of probe questions. It surfaced nine of the seventeen events I
had coded, including one I had missed, so it checked the reading and did not replace
it.

## What the record shows

![Offices the program reached and when they were read in.](out/fig1_coverage.png)

**Figure 1.** Offices the program reached (gray) and read-ins (blue), October 2001 to
May 2003. Orange marks a refused read-in request; each tick is one Authorization.

By January 2002 the program had reached eight offices. Coverage of each legal office
stopped at one person: one judge of eleven, OIPR's Counsel alone, and no one in the
Deputy Attorney General's office or at the head of OLC.

The corrections came from elsewhere. Of the seventeen events in the record, none came
from the designated reviewer and twelve came from people who ran operations or handled
the paperwork. The NSA Director declined to use the first Authorization's reach into
purely domestic content. The presiding FISA judge asked to see the Authorization itself
after finding OLC's letter too general. An FBI unit chief rebuilt a failing lead
process.

## Why more lawyers would not have been enough

Suppose each reviewer catches a given error with probability *p*, and a share *β* of
errors are common-cause: everyone working from the same account of the facts shares
the blind spot. The chance an error survives *k* reviewers is

```
P(miss) = β(1 − p) + (1 − β)(1 − p)^k
```

The second term shrinks as reviewers are added. The first does not, so reviewers who
share one account can never push the miss rate below β(1 − p).

![The reliability model.](out/fig2_reliability.png)

**Figure 2.** A. Chance an error survives *k* reviewers (*p* = 0.5). B. Effective
independent reviews from sixteen renewals as the correlation between them rises.

| Review design (*p* = 0.5) | Chance an error survives | Range for *p* = 0.3–0.7 |
|---|---|---|
| One lawyer (what happened) | 50% | 30–70% |
| Three OLC lawyers working from the same facts | 35% | 19–56% |
| Three reviewers with independent facts | 16% | 5–38% |

The sixteen renewals help less than their number suggests. If successive reviews are
correlated by *ρ*, then *n* of them are worth *n* / (1 + (*n* − 1)*ρ*) independent
reviews: sixteen at *ρ* = 0, 1.9 at *ρ* = 0.5, and 1.1 at *ρ* = 0.9.

The documented errors fit the structure. Four were doctrinal, such as the absence of
any discussion of *Youngstown*, and a second lawyer could have caught those. Four were
factual, such as early memoranda that analyzed a program NSA was not running, and only
a reader with independent facts catches that kind.

## The answer

Secrecy did not require a single reviewer; the design of access did. A small
compartmented group drawn from OLC, OIPR and the FISA Court would have kept the
program as secret as the White House wanted and given its legal review readers with
their own facts.

The [Crossfire Hurricane study](../Crossfire-Hurricane/) tests this conclusion against
a case that had sixteen reviewers, and corrects it.

## Cautions

- **The record leans one way.** The officials best placed to explain the program's
  legal origins declined to speak to the Inspector General.
- **The model is illustrative.** *p* and *β* cannot be estimated from this report.
  `src/check.py` verifies that the ordering in the table holds for every *p* and *β*,
  and the numbers themselves are not a measurement.
- **Small sample, one coder.** Seventeen events and eight errors, coded by me. Dates
  the report gives only approximately are marked in each table's `_basis` column.

## Reproducing it

`make result` and `make check` run from the committed tables alone. `make extract`
re-runs the retrieval and needs the report PDF at the path in `src/settings.py` and
the encoder fetched by
[`Trump-Youngstown/scripts/get_model.sh`](../Trump-Youngstown/scripts/get_model.sh).
Report page *X* is PDF page *X* + 6 in the copy used here.

The report is a work of the federal government, declassified and released by the
Department of Justice. It is not redistributed here. Code is MIT-licensed, the writing
CC BY 4.0. See [the repository root](../README.md#license).
