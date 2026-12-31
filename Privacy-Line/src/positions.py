"""Uncertainty for the per-text positions in fig2_positions.png (A - B, in similarity points).

Two checks, both on the scores main.py already plots. (1) A bootstrap over each text's
paragraphs gives an interval for its position and the share of its paragraphs that lean
toward Smith's dissents. (2) Smith's side A and side B paragraphs are reassigned at random
(same sizes) and every position recomputed. Side B has more paragraphs, so a best-match
score drifts below zero for any text; the random splits give the neutral point and show
how often a gap as large as the real one between a text and the pooled majorities arises.
"""

import numpy as np

import settings
from records import load_cases, load_facts, load_paragraphs, load_smith_sections, load_texts
from within import build_reference

BOOTSTRAPS = 4000


def main() -> None:
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	reference = build_reference(paragraphs, vectors, load_smith_sections(settings.DATA_DIR))
	facts = load_facts(settings.DATA_DIR) if settings.DROP_FACTS else set()
	cases = [c.id for c in load_cases(settings.DATA_DIR) if c.role == "comparison"]
	kept = [i for i, p in enumerate(paragraphs) if p.source in cases and (p.source, p.author, p.part) not in facts]

	groups = {"majorities (pooled)": [i for i in kept if paragraphs[i].role in settings.CONTROLLING_ROLES]}
	for case in cases:
		for opinion in sorted({paragraphs[i].opinion for i in kept if paragraphs[i].source == case}):
			rows = [i for i in kept if paragraphs[i].source == case and paragraphs[i].opinion == opinion]
			if len(rows) >= settings.MIN_OPINION_PARAGRAPHS:
				groups[f"{case}: {paragraphs[rows[0]].author}, {paragraphs[rows[0]].role}"] = rows
	for text in load_texts(settings.DATA_DIR):
		groups[text.id] = [i for i, p in enumerate(paragraphs) if p.source == text.id]

	similarity = {name: vectors[rows] @ reference.vectors.T for name, rows in groups.items()}
	side_a, side_b = np.flatnonzero(reference.side_a), np.flatnonzero(reference.side_b)
	per_paragraph = {name: 100 * (s[:, side_a].max(axis = 1) - s[:, side_b].max(axis = 1)) for name, s in similarity.items()}

	rng = np.random.default_rng(settings.SEED)
	pool = np.concatenate([side_a, side_b])
	null = {name: np.empty(settings.PERMUTATIONS) for name in groups}
	for k in range(settings.PERMUTATIONS):
		shuffled = rng.permutation(pool)
		a, b = shuffled[:len(side_a)], shuffled[len(side_a):]
		for name, s in similarity.items():
			null[name][k] = 100 * (s[:, a].max(axis = 1).mean() - s[:, b].max(axis = 1).mean())

	base = "majorities (pooled)"
	print(f"Side A {len(side_a)} paragraphs, side B {len(side_b)}; neutral point for the pooled majorities {null[base].mean():+.2f}")
	print(f"{'text':<44}{'n':>4}{'A - B':>8}{'95% interval':>18}{'toward B':>10}{'gap to majorities':>19}{'p':>8}")
	for name, scores in per_paragraph.items():
		resampled = [rng.choice(scores, len(scores)).mean() for _ in range(BOOTSTRAPS)]
		low, high = np.percentile(resampled, [2.5, 97.5])
		gap = scores.mean() - per_paragraph[base].mean()
		gap_null = null[name] - null[base]
		p = float((np.abs(gap_null - gap_null.mean()) >= abs(gap - gap_null.mean())).mean())
		tail = "" if name == base else f"{gap:>+19.2f}{p:>8.3f}"
		print(f"{name:<44}{len(scores):>4}{scores.mean():>+8.2f}{f'[{low:+.1f}, {high:+.1f}]':>18}{(scores < 0).mean():>10.0%}{tail}")


if __name__ == "__main__":
	main()
