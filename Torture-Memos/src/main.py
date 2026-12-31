"""Align each pair in data/pairs.csv, build both figures, and print every number the paper cites."""

import csv
from collections import Counter

import numpy as np

import settings
from align import align, get_threshold, mutual_best, retention_by_section, select
from figures import apply_style, plot_alignment, plot_retention
from records import load_documents, load_pairs, load_paragraphs, load_sections


def write_alignment(path, alignment, source, target) -> None:
	with path.open("w", newline = "") as handle:
		writer = csv.writer(handle)
		writer.writerow(["source_index", "source_page", "source_section", "best_target_index", "best_target_page", "best_target_section", "score", "retained", "source_text", "target_text"])
		for i, p in enumerate(source):
			j = int(alignment.best_index[i])
			writer.writerow([p.index, p.page, p.section, target[j].index, target[j].page, target[j].section, f"{alignment.best_score[i]:.4f}", int(alignment.retained()[i]), p.text[:200], target[j].text[:200]])


def main() -> None:
	documents = load_documents(settings.DATA_DIR)
	sections = {(s.doc, s.section): s for s in load_sections(settings.DATA_DIR)}
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	_, control_vectors = select(paragraphs, vectors, settings.CONTROL_DOC)

	settings.FIGURE_DIR.mkdir(exist_ok = True)
	apply_style()
	results = {}
	for pair in load_pairs(settings.DATA_DIR):
		source, source_vectors = select(paragraphs, vectors, pair.source)
		target, target_vectors = select(paragraphs, vectors, pair.target)
		threshold = get_threshold(source_vectors, control_vectors, settings.CONTROL_QUANTILE)
		alignment = align(pair.source, pair.target, source_vectors, target_vectors, threshold, f"{documents[pair.target].label.split(' (')[0]}, {documents[pair.target].date.year}")
		results[pair.id] = (pair, alignment, source, target)
		write_alignment(settings.DATA_DIR / f"alignment_{pair.id}.csv", alignment, source, target)

		retained = alignment.retained()
		print(f"\n{pair.label}: {len(source)} -> {len(target)} paragraphs; control threshold {threshold:.3f}")
		print(f"  retained overall: {retained.sum()}/{len(source)} = {retained.mean():.0%}; mutual best matches: {len(mutual_best(alignment))}")
		for section, count, kept, mean_score in retention_by_section(alignment, source):
			label = sections[(pair.source, section)].label if (pair.source, section) in sections else section or "(unsectioned)"
			print(f"  {label[:58]:<60}{kept:3d}/{count:<4d}{kept / count if count else 0:5.0%}  mean {mean_score:.3f}")
		landed = Counter(target[j].section for j in alignment.best_index[retained])
		print("  retained paragraphs land in: " + ", ".join(f"{sections[(pair.target, name)].short_label if (pair.target, name) in sections else name or '(unsectioned)'} {n}" for name, n in landed.most_common()))

	figure_pairs = [results[p] for p in settings.FIGURE_PAIRS]
	overlays = [results[settings.FIGURE_OVERLAYS[p]][1] if p in settings.FIGURE_OVERLAYS else None for p in settings.FIGURE_PAIRS]
	print(plot_alignment([(a, s, t, p.label) for p, a, s, t in figure_pairs], sections, settings.FIGURE_DIR / "fig1_alignment.png"))
	print(plot_retention([(a, s, p.label, o) for (p, a, s, t), o in zip(figure_pairs, overlays)], sections, settings.FIGURE_DIR / "fig2_retention.png"))
	print(f"\nUnverified section boundaries: {sum(s.verified != 'yes' for s in sections.values())} of {len(sections)}")


if __name__ == "__main__":
	main()
