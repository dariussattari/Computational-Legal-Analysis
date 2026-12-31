"""Paragraph alignment between a source memo and the memo that replaced it."""

from dataclasses import dataclass

import numpy as np

from records import Paragraph


@dataclass(frozen = True)
class Alignment:
	source: str
	target: str
	scores: np.ndarray  # (n_source, n_target) cosine similarities
	best_index: np.ndarray  # per source paragraph, index of its best target paragraph
	best_score: np.ndarray
	threshold: float
	target_label: str = ""  # display name of the target memo, for figure legends

	def retained(self) -> np.ndarray:
		result = self.best_score >= self.threshold
		return result


def select(paragraphs: list[Paragraph], vectors: np.ndarray, doc: str) -> tuple[list[Paragraph], np.ndarray]:
	indices = [i for i, p in enumerate(paragraphs) if p.doc == doc]
	result = ([paragraphs[i] for i in indices], vectors[indices])
	return result


def get_threshold(source_vectors: np.ndarray, control_vectors: np.ndarray, quantile: float) -> float:
	"""A high quantile of the best match each source paragraph finds in unrelated legal text."""
	best = (source_vectors @ control_vectors.T).max(axis = 1)
	result = float(np.quantile(best, quantile))
	return result


def align(source: str, target: str, source_vectors: np.ndarray, target_vectors: np.ndarray, threshold: float, target_label: str = "") -> Alignment:
	scores = source_vectors @ target_vectors.T
	best_index = scores.argmax(axis = 1)
	result = Alignment(source, target, scores, best_index, scores.max(axis = 1), threshold, target_label)
	return result


def retention_by_section(alignment: Alignment, source_paragraphs: list[Paragraph]) -> list[tuple[str, int, int, float]]:
	"""(section, paragraphs, retained, mean best score) in document order."""
	result = []
	retained = alignment.retained()
	for section in dict.fromkeys(p.section for p in source_paragraphs):
		mask = np.array([p.section == section for p in source_paragraphs])
		result.append((section, int(mask.sum()), int(retained[mask].sum()), float(alignment.best_score[mask].mean())))
	return result


def mutual_best(alignment: Alignment) -> list[tuple[int, int, float]]:
	"""Pairs that are each other's best match: the backbone of the diagonal."""
	target_best = alignment.scores.argmax(axis = 0)
	result = [(i, int(j), float(alignment.scores[i, j])) for i, j in enumerate(alignment.best_index) if target_best[j] == i]
	return result
