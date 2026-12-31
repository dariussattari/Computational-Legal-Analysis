# Did the Standard Change, or Only the Words?

**Darius Sattari**

> In December 2004 the Office of Legal Counsel withdrew its August 2002 torture
> memorandum (Bybee I) and replaced it with one that "supersedes the August 2002
> Memorandum in its entirety." A footnote on the same page says that none of the
> Office's earlier conclusions "would be different under the standards set forth in
> this memorandum." Aligning every paragraph of each memorandum with its replacement
> shows how both sentences are true. The withdrawal removed the two Parts of Bybee I
> that no approval had relied on, and the analysis that approved the techniques was
> carried forward almost whole.

| | |
|---|---|
| Corpus | 10 OLC documents (2002–2009) and one control opinion, 1,796 paragraphs |
| Bybee I → Levin, Parts I–II (statute, Convention) | 74% and 83% of paragraphs carried forward |
| Bybee I → Levin, Parts V–VI (Commander-in-Chief power, defenses) | 10% and 11% (4 of 41, 4 of 35) |
| Bybee II → 2005 Techniques memo, legal analysis | 96% (44 of 46) |
| 2005 Techniques memo, standards section traced to Levin | 89% |
| 2005 Techniques memo, application section traced to Bybee II | 74% |
| Bybee I Parts V / VI / I–IV matched in the 2009 Status memo | 63% / 37% / 5% |
| 2009 Status memo paragraphs that match Bybee I | 14, all 14 in Part V |

**Status: draft.** The analysis is complete and the section boundaries are verified
against the PDFs; the paper is being written.

```bash
make all       # paragraphs + embeddings -> alignments, figures, numbers -> check
make result    # the tables above, if data/proc is already built
```

---

## The chain

| Document | Date | What it did |
|---|---|---|
| Bybee I, *Standards of Conduct for Interrogation* | Aug. 1, 2002 | Set the legal standard. Withdrawn June 2004. |
| Bybee II, *Interrogation of al Qaeda Operative* | Aug. 1, 2002 | Applied it: approved ten techniques for Abu Zubaydah. |
| Levin, *Legal Standards Applicable Under 18 U.S.C. §§ 2340–2340A* | Dec. 30, 2004 | Replaced Bybee I "in its entirety." |
| Bradbury, *Techniques* | May 10, 2005 | Redid Bybee II under Levin's standard, for thirteen techniques. |
| Bradbury, *Status of Certain OLC Opinions* | Jan. 15, 2009 | Disavowed propositions in the 2001–2003 opinions. |
| OLC, *Withdrawal of Four Opinions* | Apr. 15, 2009 | Withdrew Bybee II and the three 2005 opinions. |

The Yoo letter, the other two May 2005 opinions and the July 2007 opinion are in the
corpus but are not aligned. `data/documents.csv` lists all eleven documents.

## The method

Each memorandum is cut into paragraphs and embedded with `bge-small-en-v1.5`, the
encoder used in every study here. For each source → replacement pair in
`data/pairs.csv`, every source paragraph is scored against every paragraph of the
replacement (cosine similarity) and keeps its best match.

A source paragraph counts as **carried forward** when its best match beats a threshold
set from a control text, *In re Sealed Case* (FISCR 2002), an opinion on a different
subject. The threshold is the 95th percentile of the best match the same source
paragraphs find in the control, so legal boilerplate alone does not count and about 5%
is what chance looks like.

Sections are hand-coded in `data/sections.csv` (PDF page and opening phrase), which is
the one judgment-call file in the study. Every boundary was checked against the PDF.

## The result

![Similarity of every paragraph of the older memorandum to every paragraph of its replacement.](out/fig1_alignment.png)

**Figure 1.** Similarity of every paragraph of the older memorandum (rows) to every
paragraph of its replacement (columns). Left: Bybee I against Levin. Right: Bybee II
against the 2005 Techniques memorandum.

![Share of each section carried forward.](out/fig2_retention.png)

**Figure 2.** Share of each section's paragraphs with a match above the control
threshold. Left: Bybee I in Levin (blue) and in the 2009 Status memorandum (orange).
Right: Bybee II in the 2005 Techniques memorandum.

**Levin kept the statutory analysis and dropped the override.** Parts I and II of
Bybee I are 74% and 83% carried forward, Parts III and IV a little over 60%. Parts V
and VI, on the Commander-in-Chief power and on necessity and self-defense, are 10% and
11%, and the eight paragraphs that do match are mostly restatements of the statute or
quotations of the Convention. Levin says the same thing in words: that discussion
"was—and remains—unnecessary, it has been eliminated from the analysis that follows."

**Bybee II never used the Parts that were dropped.** It does not mention the
Commander-in-Chief power, necessity or self-defense. Its analysis rests on Part I of
Bybee I alone, so deleting Parts V and VI could not change its answer.

**The analysis that did the work survived.** 44 of the 46 paragraphs of Bybee II's
legal analysis have a match in the 2005 Techniques memorandum, against 69% of its
facts. In the other direction the Techniques memorandum separates into its two
sources: 89% of its standards section traces to Levin, and 74% of its application
section traces to Bybee II. The memorandum says it "confirms the conclusion" of Bybee
II, and it too disclaims reliance on the Commander-in-Chief power or on defenses.

**The 2009 disavowal is the mirror image.** The Status memorandum has a match for 63%
of Part V, 37% of Part VI and 5% of Parts I–IV. All fourteen of its paragraphs that
match Bybee I land in Part V. The Parts Levin called unnecessary in 2004 are the Parts
OLC called wrong in 2009.

## Checks and limits

- **Carried forward is not endorsed.** The score measures engagement. Bybee I's
  organ-failure passage scores 0.91, in the top 4% of the memorandum, and its match in
  Levin is the paragraph that ends "We do not agree with those statements."
- **The ordering does not depend on the threshold.** From the 90th percentile of the
  control to its single best match, Parts I–II fall from 84% to 58% and Parts V–VI from
  18% to 4%. `src/check.py` asserts this ordering, and the two others above, at four
  thresholds.
- **Paragraph windows.** Long blocks are wrapped at 1,000 characters. Setting
  `WINDOW_AT_SENTENCES = True` in `src/settings.py` cuts at sentence breaks instead;
  no section moves by more than nine points.
- **Sanity checks.** A memorandum aligned with itself is fully retained, and against
  the control it retains about 5%.
- **OCR.** The 2005 memoranda are fax scans with a rough text layer, which makes
  their numbers conservative. Footnotes are read as paragraphs where they fall on the
  page, so a footnote that runs onto the next page can be tagged with the next section.
- **Scope.** Only the Techniques memorandum is aligned among the three May 2005
  opinions.

## Sources

All ten OLC documents are works of the federal government, published by the
Department of Justice, and *In re Sealed Case* is a published opinion, 310 F.3d 717
(FISCR 2002). They are not redistributed here. `data/documents.csv` gives each
document's title, date and expected file name under the folder named by `NATSEC_DIR`
in `src/settings.py`, and `cover_pages` records the one cover page on my reading
copies. Page numbers in `data/sections.csv` are PDF pages and include that cover page.

## Behind the numbers

| Where | What |
|---|---|
| [`data/documents.csv`](data/documents.csv) | The eleven documents and their place in the chain. |
| [`data/sections.csv`](data/sections.csv) | Hand-coded section boundaries for Bybee I, Levin, Bybee II and the Techniques memorandum. |
| [`data/pairs.csv`](data/pairs.csv) | The source → replacement pairs that are aligned, in both directions. |
| `data/alignment_<pair>.csv` | For each source paragraph: its best match, the score, and whether it clears the threshold. |
| [`src/`](src/) | `extract.py` (paragraphs, sections, embeddings), `align.py` (the alignment), `main.py` (every number above, both figures), `check.py` (the one runnable check). |
| [`out/`](out/) | The two figures. |
| [`Makefile`](Makefile) | Every step, in order. |

The encoder is the one fetched by
[`Trump-Youngstown/scripts/get_model.sh`](../Trump-Youngstown/scripts/get_model.sh).
Code is MIT-licensed, the writing CC BY 4.0. See [the repository root](../README.md#license).
