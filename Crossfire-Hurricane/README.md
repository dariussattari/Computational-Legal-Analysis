# Many Reviewers, One Fact Source

**Darius Sattari**

> The [Stellar Wind study](../Stellar-Wind/) blamed a failed legal review on a single
> reviewer and recommended more of them. The Carter Page FISA applications test that
> fix. Sixteen people reviewed the first application, and seventeen significant errors
> and omissions still reached the court. Sorting each error by who could have caught
> it shows why: fourteen of the seventeen could be seen only with the case team's own
> information, and every reviewer got the facts from the case team.

| | |
|---|---|
| Source | DOJ OIG, *Review of Four FISA Applications and Other Aspects of the FBI's Crossfire Hurricane Investigation* (Dec. 2019) |
| Applications | 4 (Oct. 21, 2016 – June 29, 2017) |
| Reviewers of the first application | 16: 2 on the case team, 13 working from the case team's account, 1 judge with the application alone |
| Significant errors and omissions | 17, of which 13 are omissions |
| Catchable only with case-team knowledge | 14 of 17 |
| Common-cause share, β̂ | 0.82 (95% Wilson interval 0.59–0.94) |
| Same share for Stellar Wind | 4 of 8 = 0.50 (0.22–0.78) |
| First-application errors still present in the last renewal | 7 of 7 |
| Modelled miss rate with 16 reviewers | 41%, against a floor of 41% |

```bash
make result    # both figures and every number above, from the committed tables
make check     # the one runnable check
```

---

## The question

More reviewers did not help here. The argument of this study is that the number of
reviewers matters less than how they get the facts. The FBI held information from many
sources, and every reviewer saw it through one channel: the case team whose work was
under review.

To test that, each of the Inspector General's seventeen errors was asked one question.
Could a reviewer holding only the application and its supporting file, the Woods File,
have caught it? Or did it take information only the case team had? The sixteen
reviewers were sorted the same way, by where their facts came from.

## The review chain

| Office | Reviewers | Source of facts |
|---|---|---|
| FBI case team (case agent, affiant) | 2 | Their own investigation |
| FBI Office of General Counsel | 3 | Case team's account |
| FBI leadership | 2 | Case team's account |
| NSD Office of Intelligence | 3 | Case team's account |
| NSD leadership | 2 | Case team's account |
| Office of the Deputy Attorney General | 3 | Case team's account |
| FISC judge | 1 | Application text only |

There was plenty of redundancy, and none of it was in facts. The government is the
only party before the FISA court, so no one was there to point out what an
application left out.

## The errors

![The seventeen errors across the four applications.](out/fig1_paper.png)

**Figure 1.** The seventeen errors across the four applications. Orange: catchable
only with the case team's own knowledge. Blue: catchable from the Woods File. Gray:
not yet present. When the later errors entered is my estimate.

Most of the errors were omissions, which cannot be seen in the text however many
people read it. Each renewal carried the first application's seven errors forward and
added new ones. None of the seventeen was corrected in a later application.

## The model, with β measured

The Stellar Wind study used a beta-factor model. Each reviewer catches a given error
with probability *p*, and a share *β* of errors are common-cause, visible only to
whoever holds the underlying facts. The chance an error survives *k* reviewers is

```
P(miss) = β(1 − p) + (1 − β)(1 − p)^k
```

Common-cause errors set a floor of β(1 − p) that no number of reviewers can get under.
For Stellar Wind, β had to be guessed. Here it can be roughly measured: fourteen of
seventeen errors were common-cause.

![The model for both cases, and the errors carried into each renewal.](out/fig2_reliability.png)

**Figure 2.** A. What the model predicts if each reviewer catches half the errors they
can see (*p* = 0.5); shading shows the uncertainty in β, and each curve flattens at
its floor. B. Errors present in each application (gray) and errors first entering
there (orange).

With one reviewer, half of all errors get through in either case. With the Page
applications' β, fifteen more reviewers cut that only to about 41%, because almost
every error is one the extra reviewers cannot see.

## The correction to the earlier study

The Stellar Wind study recommended reading in more reviewers and did not ask whether
they would bring facts of their own. The Page applications had every office read in
and one channel to the facts. Signatures measure how many people read a document. The
fix is at least one reviewer outside the case team with direct access to the source
file, the handling agent or the other agency. The intelligence field has a name for
the failure, circular reporting, and its remedy is to count sources and not reports.

## Cautions

- **Only errors that got through can be counted.** Any error a reviewer caught never
  reached the report, so the true common-cause share is probably lower than 0.82.
- **The coding is mine and was done from the Executive Summary** (pp. viii–xii). The
  `verified` column in `data/errors.csv` is `no` for every row: the entry dates of the
  renewal errors are approximate (`first_app_basis` says why), and the page cites to
  Chapters Five and Eight were never filled in.
- **Four calls drive β̂.** The `catchable_by` coding of items 2, 4, 13 and 14 is the
  judgment a reader is most likely to dispute. It lives in one column of one file.
- **The model treats sixteen different reviewers as identical,** and *p* = 0.5 is
  illustrative. The flattening does not depend on *p*; the 41% does.
- The Stellar Wind comparison (eight errors, four of them factual) is fixed in
  `src/settings.py` and comes from that study's `data/errors.csv`.

## Behind the numbers

| Where | What |
|---|---|
| [`data/applications.csv`](data/applications.csv) | The four applications, with certifier and approver |
| [`data/reviewers.csv`](data/reviewers.csv) | The review chain for the first application and each reviewer's fact source |
| [`data/errors.csv`](data/errors.csv) | The seventeen errors, coded by kind, where the contradicting fact was held, who could have caught it, and which application it entered |
| [`data/candidates.csv`](data/candidates.csv) | Sentences from Chapters Five and Eight retrieved by the embedding model |
| [`src/`](src/) | `model.py` (the reliability model, β̂ with a Wilson interval, persistence), `main.py` (every number above), `check.py` |
| [`paper/paper_figs.py`](paper/paper_figs.py) | Draws Figure 1 as it appears in the paper, with short row labels (`make paper`) |

`make result` and `make check` run from the committed tables alone. `make extract`
re-runs the retrieval and needs the report PDF at the path in `src/settings.py` and
the encoder fetched by
[`Trump-Youngstown/scripts/get_model.sh`](../Trump-Youngstown/scripts/get_model.sh).
In the copy used here, Executive Summary page *n* is PDF page *n* + 3 and report page
*X* is PDF page *X* + 33.

The report is a work of the federal government and is not redistributed here. Code is
MIT-licensed, the writing CC BY 4.0. See [the repository root](../README.md#license).
