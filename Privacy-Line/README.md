# Which Side of *Smith* Survived?

**Darius Sattari**

> *Smith v. Maryland* (1979) held that what a person hands to a company is not private
> from the government. The Court has since narrowed that rule in *Jones*, *Riley*,
> *Carpenter* and *Chatrie*. Has the government also stopped reasoning like the
> *Smith* majority? Scoring every paragraph of fourteen later opinions and three
> outside texts between *Smith*'s majority and its two dissents gives a split answer.
> The Court argues from the middle. The intelligence community's own 2024 framework
> for buying commercial data sits with the dissents, further from *Smith*'s reasoning
> than any majority the Court has written, while its legal premise stays with the
> majority.

| Text | Position (A − B) | 95% interval | Paragraphs leaning to the dissents | Gap to the Court's majorities, *p* |
|---|---|---|---|---|
| The four later majorities, pooled | −0.31 | −0.6 to +0.0 | 51% | |
| Sotomayor, *Jones* concurrence | −3.05 | −4.5 to −1.5 | 85% | 0.022 |
| ODNI framework for commercially available information (2024) | −2.69 | −3.1 to −2.2 | 91% | 0.011 |
| Ayoub, Brennan Center (2026) | −2.91 | −3.6 to −2.2 | 90% | 0.014 |
| Kerr, *Buying Data and the Fourth Amendment* (2021) | +0.45 | −0.1 to +1.0 | 38% | 0.46 |

Positive means a text sounds more like *Smith*'s third-party reasoning (side A),
negative more like its dissents (side B). Intervals are a bootstrap over the text's
paragraphs. The *p*-value asks how often a random split of *Smith*'s paragraphs puts a
text as far from the Court's majorities as the real split does.

```bash
make all         # paragraphs -> embeddings -> deltas and positions -> uncertainty -> check
make positions   # the table above, if data/proc is already built
```

---

## The design

This is the design of the [*Youngstown* study](../Trump-Youngstown/) with *Smith* in
Justice Jackson's place.

- **Side A** is the *Smith* majority's reasoning: the passage holding that there is no
  expectation of privacy in numbers conveyed to the phone company, and the *Miller*
  assumption-of-risk passage.
- **Side B** is both dissents. Marshall argued that risk is not choice and that a risk
  rule lets the government define the scope of privacy. Stewart argued that dialed
  numbers reveal "the most intimate details of a person's life." They are pooled
  because later majorities adopt both.
- The *Katz* framework and the description of the pen register are shared ground and
  sit on neither side. Facts and background Parts are dropped from every opinion.

Every paragraph of every later opinion gets a score for how much more it resembles
side A than side B. The same is done for three outside texts: the ODNI *IC Policy
Framework for Commercially Available Information*, Professor Kerr's essay defending
purchases under a "willing seller" rule, and a Brennan Center piece on the
government's consolidation of personal data.

## The result

![Every opinion and outside text on one axis.](out/fig2_positions.png)

**Figure 1.** Where each text sits between *Smith*'s dissents (left) and its majority's
third-party reasoning (right). Orange: majorities. Blue: separate opinions. Gray:
outside texts.

**The Court argues from the middle.** The majorities that narrow *Smith* in *Riley*,
*Carpenter* and *Chatrie* (−0.0 to −0.4) cannot be told apart from the dissents that
defend it, those of Justices Kennedy and Alito (−0.3 to +0.1). The property-minded
opinions of Justices Scalia, Thomas and Gorsuch lean toward the dissents (−1.2 to
−1.4), but random splits of *Smith* produce a gap that size four to five times in ten.

**One opinion stands apart.** Justice Sotomayor's *Jones* concurrence, the first to
call for reconsidering the rule, sits at −3.0.

**The intelligence community's framework sits with her.** The ODNI framework and the
Brennan Center piece are about two and a half points past the Court's majorities, a
gap random splits reach about once in a hundred. Nine of ten framework paragraphs
lean toward the dissents. Kerr is the one outside text that stays with the Court.

The framework writes in Stewart's and Marshall's vocabulary. It opens by acknowledging
that commercial datasets "can reveal sensitive and intimate personal details and
activities." Yet the same page says that intelligence elements "lawfully access,
collect, and process" this information like any other purchaser. That premise is
*Smith* plus the willing-seller rule. The framework adopts the dissents' two premises
in writing and builds safeguards on them, and what keeps purchases outside *Carpenter*
is the line between compelling records and buying them, which the Court has not yet
addressed.

## The null result

The first design asked the *Youngstown* question directly: within each divided case,
does the majority lean on side A more than its separate opinions do?

![Delta by case with the permutation null.](out/fig1_deltas.png)

**Figure 2.** Δ for each divided case, against 4,000 random splits of *Smith*'s
paragraphs.

| Case | Δ | *p* |
|---|---|---|
| *Jones* (2012) | −0.0 | 0.98 |
| *Riley* (2014) | +0.7 | 0.20 |
| *Carpenter* (2018) | +0.6 | 0.40 |
| *Chatrie* (2026) | +0.2 | 0.64 |
| Mean | +0.4 | 0.12 |

It is null. The likely reason is that these cases split three ways and not two:
*Katz*-privacy majorities, third-party defenders (Kennedy, Alito) and property
originalists (Thomas, Gorsuch), who reject *Smith* and *Katz* alike. Pooling the
separate opinions averages the second and third camps away. An earlier pass had shown
*Riley* at +1.6 (*p* = 0.04); that came from paragraphs cut mid-sentence and from
facts sections, and it did not survive fixing them.

Two other splits of *Smith* (Marshall alone; *Miller* against Marshall) give the same
null. Using only the no-actual-expectation passage as side A gives *Riley* +1.9,
*Carpenter* +2.6 and *Chatrie* +1.9 (*p* = 0.03–0.05) and *Jones* −1.6. That is one
variant of three, so it is not a finding on its own. The study rests on the
per-text positions and not on Δ.

## Cautions

- **Emphasis, not endorsement.** Opinions that narrow *Smith* still quote it, so
  similarity can reflect engagement as easily as agreement.
- **Genre.** The ODNI framework may sound like the dissents partly because of what a
  privacy policy document is. The claim is about its rhetoric against its legal
  premise, not about the intelligence community's intent.
- **Small reference.** *Smith* is 46 paragraphs, 12 on side A and 18 on side B, which
  is why every position is reported with a random-split null.
- **One coder.** The sections of *Smith* are hand-coded, verified against the opinion
  text with U.S. Reports pin cites.

## Behind the numbers

| Where | What |
|---|---|
| [`data/cases.csv`](data/cases.csv), [`data/texts.csv`](data/texts.csv) | The five opinions and three outside texts, with expected file names |
| [`data/smith_sections.csv`](data/smith_sections.csv) | Hand-coded sections of *Smith* by opinion and paragraph. The sides are chosen in `src/settings.py`. This is the judgment-call file. |
| [`data/facts.csv`](data/facts.csv) | Facts and background Parts dropped from every opinion before scoring |
| [`src/`](src/) | `segment.py` (opinions, Parts, sentence-aligned windows), `embed.py`, `within.py` (the contrast and the permutation null), `main.py` (Δ and both figures), `positions.py` (the headline table), `check.py` |
| [`out/`](out/) | The two figures |

**Sources.** The opinions are read from Cornell LII pages; Supreme Court opinions are
federal government works. The ODNI framework is a federal government document.
Kerr's essay (Hoover Institution, 2021) and the Brennan Center piece are their
authors' and publishers' work; they are scored here and not redistributed. None of
the source files is in this repository. `src/settings.py` names the folder the
pipeline reads them from, and the two `data/*.csv` files give the file names.
Opinions under three paragraphs after the facts cut (one *Chatrie* dissent) are
excluded.

The encoder is the one fetched by
[`Trump-Youngstown/scripts/get_model.sh`](../Trump-Youngstown/scripts/get_model.sh).
Code is MIT-licensed, the writing CC BY 4.0. See [the repository root](../README.md#license).
