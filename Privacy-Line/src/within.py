"""The within-case contrast from the Youngstown paper, with Smith v. Maryland as the reference.

For an opinion O and a group of Smith paragraphs S, lean(O, S) is the mean over O's
paragraphs of their best similarity to any paragraph in S. Each opinion's overall
resemblance to Smith (its lean on all of Smith) is subtracted first, so citing Smith
more often does not raise the score. The contrast is side A (the majority's
third-party reasoning) minus side B (Smith's dissents); delta for a case is that
contrast for the controlling opinion minus the same contrast pooled over its
separate opinions. Scores are in similarity points (x100).
"""

from dataclasses import dataclass

import numpy as np

import settings
from records import Paragraph, SmithSection


@dataclass(frozen = True)
class Reference:
	vectors: np.ndarray  # all Smith paragraphs used as reference
	side_a: np.ndarray  # boolean mask over vectors
	side_b: np.ndarray


def build_reference(paragraphs: list[Paragraph], vectors: np.ndarray, sections: list[SmithSection], side_a: tuple[str, ...] = settings.SIDE_A, side_b: tuple[str, ...] = settings.SIDE_B) -> Reference:
	rows, in_a, in_b = [], [], []
	for i, p in enumerate(paragraphs):
		if p.source != settings.REFERENCE_CASE:
			continue
		section = next((s for s in sections if s.opinion == p.opinion and s.first <= p.index <= s.last), None)
		if section is None:
			continue
		rows.append(i)
		in_a.append(section.section in side_a)
		in_b.append(section.section in side_b)
	result = Reference(vectors[rows], np.array(in_a), np.array(in_b))
	return result


def lean(opinion_vectors: np.ndarray, reference_vectors: np.ndarray) -> float:
	"""Mean over the opinion's paragraphs of the best match in the reference group."""
	result = float((opinion_vectors @ reference_vectors.T).max(axis = 1).mean())
	return result


def contrast(opinion_vectors: np.ndarray, reference: Reference, side_a: np.ndarray, side_b: np.ndarray) -> float:
	"""100 x [(lean on A - overall) - (lean on B - overall)] = 100 x (lean on A - lean on B)."""
	result = 100 * (lean(opinion_vectors, reference.vectors[side_a]) - lean(opinion_vectors, reference.vectors[side_b]))
	return result


def axis_score(opinion_vectors: np.ndarray, reference: Reference, side_a: np.ndarray, side_b: np.ndarray) -> float:
	"""Projection on the axis from side B's centroid to side A's centroid (x100), averaged over paragraphs.

	The Youngstown paper's axis approach; more sensitive than best-match leans when
	the two sides differ in theme rather than in any one paragraph.
	"""
	axis = reference.vectors[side_a].mean(axis = 0) - reference.vectors[side_b].mean(axis = 0)
	axis = axis / np.linalg.norm(axis)
	result = float(100 * (opinion_vectors @ axis).mean())
	return result


def opinion_groups(paragraphs: list[Paragraph], vectors: np.ndarray, case: str, facts: set[tuple[str, str, str]] = frozenset(), min_paragraphs: int = 1) -> dict[int, tuple[str, str, np.ndarray]]:
	"""opinion index -> (role, author, vectors) for one case, without facts Parts and short opinions."""
	result = {}
	for opinion in sorted({p.opinion for p in paragraphs if p.source == case}):
		rows = [i for i, p in enumerate(paragraphs) if p.source == case and p.opinion == opinion and (p.source, p.author, p.part) not in facts]
		if len(rows) >= min_paragraphs:
			result[opinion] = (paragraphs[rows[0]].role, paragraphs[rows[0]].author, vectors[rows])
	return result


def case_delta(groups: dict[int, tuple[str, str, np.ndarray]], reference: Reference, side_a: np.ndarray, side_b: np.ndarray) -> float | None:
	controlling = [v for role, _, v in groups.values() if role in settings.CONTROLLING_ROLES]
	separate = [v for role, _, v in groups.values() if role in settings.SEPARATE_ROLES]
	if not controlling or not separate:
		return None
	result = contrast(np.vstack(controlling), reference, side_a, side_b) - contrast(np.vstack(separate), reference, side_a, side_b)
	return result


def permutation_null(groups_by_case: dict[str, dict], reference: Reference, permutations: int, seed: int) -> dict[str, np.ndarray]:
	"""Reassign Smith's paragraphs to sides A and B at random (same sizes) and recompute every delta."""
	rng = np.random.default_rng(seed)
	pool = np.flatnonzero(reference.side_a | reference.side_b)
	n_a = int(reference.side_a.sum())
	result = {case: np.empty(permutations) for case in groups_by_case}
	for k in range(permutations):
		shuffled = rng.permutation(pool)
		side_a = np.zeros(len(reference.vectors), bool)
		side_b = np.zeros(len(reference.vectors), bool)
		side_a[shuffled[:n_a]] = True
		side_b[shuffled[n_a:]] = True
		for case, groups in groups_by_case.items():
			result[case][k] = case_delta(groups, reference, side_a, side_b)
	return result


def tail_probability(null: np.ndarray, observed: float) -> float:
	result = float((np.abs(null) >= abs(observed)).mean())
	return result
