"""Compute delta for every divided case, the permutation null, the outside texts' positions, and both figures."""

import json

import numpy as np

import settings
from figures import apply_style, plot_deltas, plot_positions
from records import load_cases, load_facts, load_paragraphs, load_smith_sections, load_texts
from within import axis_score, build_reference, case_delta, contrast, opinion_groups, permutation_null, tail_probability


def short_name(case: str) -> str:
	"""'United States v. Jones' -> 'Jones'; 'Riley v. California' -> 'Riley'."""
	parties = case.split(" v. ")
	result = parties[1] if parties[0] == "United States" else parties[0]
	return result


def main() -> None:
	cases = [c for c in load_cases(settings.DATA_DIR) if c.role == "comparison"]
	texts = load_texts(settings.DATA_DIR)
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	sections = load_smith_sections(settings.DATA_DIR)
	reference = build_reference(paragraphs, vectors, sections)
	print(f"Reference: {len(reference.vectors)} Smith paragraphs; side A {settings.SIDE_A} {reference.side_a.sum()}, side B {settings.SIDE_B} {reference.side_b.sum()}")

	facts = load_facts(settings.DATA_DIR) if settings.DROP_FACTS else set()
	dropped = sum((p.source, p.author, p.part) in facts for p in paragraphs)
	print(f"Facts Parts dropped: {len(facts)} ({dropped} paragraphs); opinions under {settings.MIN_OPINION_PARAGRAPHS} paragraphs excluded")
	groups_by_case = {c.id: opinion_groups(paragraphs, vectors, c.id, facts, settings.MIN_OPINION_PARAGRAPHS) for c in cases}
	for case in cases:
		kept = {author for _, author, _ in groups_by_case[case.id].values()}
		short = sorted({p.author for p in paragraphs if p.source == case.id} - kept)
		if short:
			print(f"  excluded from {case.id}: {', '.join(short)}")
	positions, rows = [], []
	for case in cases:
		groups = groups_by_case[case.id]
		print(f"\n{case.case} ({case.year})")
		for opinion, (role, author, v) in groups.items():
			score = contrast(v, reference, reference.side_a, reference.side_b)
			print(f"  {role:<24}{author:<11}{len(v):4d} paragraphs   A - B = {score:+.1f}   axis = {axis_score(v, reference, reference.side_a, reference.side_b):+.1f}")
			positions.append((f"{short_name(case.case)} ({case.year}): {author}, {role.replace('_', ' ')}", "majority" if role in settings.CONTROLLING_ROLES else "dissent", score))
		delta = case_delta(groups, reference, reference.side_a, reference.side_b)
		if delta is not None:
			rows.append((f"{short_name(case.case)} ({case.year})", delta))
			print(f"  delta = {delta:+.1f}")

	null = permutation_null(groups_by_case, reference, settings.PERMUTATIONS, settings.SEED)
	labelled = [(label, delta, tail_probability(null[case.id], delta)) for (label, delta), case in zip(rows, cases)]
	print(f"\nDeltas with two-sided permutation p ({settings.PERMUTATIONS} random splits of Smith's paragraphs):")
	for label, delta, p in labelled:
		print(f"  {label:<40}{delta:+6.1f}   p = {p:.3f}")
	mean_delta = float(np.mean([d for _, d, _ in labelled]))
	mean_null = np.mean(np.vstack([null[c.id] for c in cases]), axis = 0)
	print(f"  mean delta {mean_delta:+.1f}; p = {tail_probability(mean_null, mean_delta):.3f}")

	print("\nRobustness: delta (p) under other splits of Smith")
	for name, side_a, side_b in settings.SIDE_VARIANTS:
		variant = build_reference(paragraphs, vectors, sections, side_a, side_b)
		variant_null = permutation_null(groups_by_case, variant, settings.PERMUTATIONS, settings.SEED)
		cells = [f"{short_name(c.case)} {d:+.1f} ({tail_probability(variant_null[c.id], d):.3f})" for c in cases for d in [case_delta(groups_by_case[c.id], variant, variant.side_a, variant.side_b)]]
		print(f"  {name:<28}" + "   ".join(cells))

	print("\nOutside texts on the same axis (A - B, no within-case contrast):")
	for text in texts:
		rows_t = [i for i, p in enumerate(paragraphs) if p.source == text.id]
		score = contrast(vectors[rows_t], reference, reference.side_a, reference.side_b)
		positions.append((f"{text.author} ({text.year}): {text.label[:34]}", "text", score))
		print(f"  {text.label[:60]:<62}{score:+.1f}   axis = {axis_score(vectors[rows_t], reference, reference.side_a, reference.side_b):+.1f}")

	settings.FIGURE_DIR.mkdir(exist_ok = True)
	apply_style()
	print(plot_deltas(labelled, {label: null[c.id] for (label, *_), c in zip(labelled, cases)}, settings.FIGURE_DIR / "fig1_deltas.png"))
	print(plot_positions(positions, settings.FIGURE_DIR / "fig2_positions.png"))
	with (settings.PROC_DIR / "results.json").open("w") as handle:
		json.dump({"deltas": labelled, "positions": positions, "side_a": list(settings.SIDE_A), "side_b": list(settings.SIDE_B)}, handle, indent = 1)


if __name__ == "__main__":
	main()
