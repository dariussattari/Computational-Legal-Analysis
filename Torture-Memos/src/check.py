"""The one runnable check: inputs exist, sections are well formed, and the alignment behaves.

Run: python3 src/check.py   (after src/extract.py)
"""

import numpy as np
import pymupdf

import settings
from align import align, get_threshold, select
from records import load_documents, load_pairs, load_paragraphs, load_sections


def check_inputs() -> None:
	documents = load_documents(settings.DATA_DIR)
	for document in documents.values():
		path = settings.NATSEC_DIR / document.path
		assert path.exists(), path
		assert len(pymupdf.open(path)) > document.cover_pages, document.id
	sections = load_sections(settings.DATA_DIR)
	for doc in {s.doc for s in sections}:
		assert doc in documents, doc
		pages = len(pymupdf.open(settings.NATSEC_DIR / documents[doc].path))
		ordered = sorted((s for s in sections if s.doc == doc), key = lambda s: s.order)
		assert [s.order for s in ordered] == list(range(1, len(ordered) + 1)), doc
		assert all(1 <= s.start_page <= s.end_page <= pages for s in ordered), doc
		assert all(a.end_page <= b.start_page for a, b in zip(ordered, ordered[1:])), doc
	pairs = load_pairs(settings.DATA_DIR)
	assert all(p.source in documents and p.target in documents for p in pairs)
	assert set(settings.FIGURE_PAIRS) <= {p.id for p in pairs}


def check_alignment() -> None:
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	assert len(paragraphs) == len(vectors)
	assert np.allclose(np.linalg.norm(vectors, axis = 1), 1.0, atol = 1e-4)
	assert all(p.section for p in paragraphs if p.doc in {"bybee1", "levin", "bybee2", "techniques2005"}), "unsectioned paragraph in a coded memo"
	_, control = select(paragraphs, vectors, settings.CONTROL_DOC)
	for doc in ("bybee1", "levin"):
		_, own = select(paragraphs, vectors, doc)
		threshold = get_threshold(own, control, settings.CONTROL_QUANTILE)
		assert 0.5 < threshold < 1.0, threshold
		# A memo aligned with itself is fully retained; against the control, about 1 - quantile.
		assert align(doc, doc, own, own, threshold).retained().all()
		assert align(doc, "control", own, control, threshold).retained().mean() <= 1 - settings.CONTROL_QUANTILE + 0.02


def get_shares(paragraphs: list, vectors: np.ndarray, control: np.ndarray, source: str, target: str, groups: tuple[set[str], set[str]], quantile: float) -> tuple[float, float]:
	"""Retained share of two groups of source sections at one control quantile."""
	rows, own = select(paragraphs, vectors, source)
	_, other = select(paragraphs, vectors, target)
	retained = align(source, target, own, other, get_threshold(own, control, quantile)).retained()
	high, low = (float(retained[[p.section in group for p in rows]].mean()) for group in groups)
	return high, low


def check_ordering() -> None:
	"""The paper's two orderings do not depend on the threshold: they hold from the 90th
	percentile of the control matches to the single best control match."""
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	_, control = select(paragraphs, vectors, settings.CONTROL_DOC)
	statute, override = {"part1_statute", "part2_cat"}, {"part5_cinc", "part6_defenses"}
	analysis, facts = {"analysis_physical", "analysis_mental", "analysis_intent"}, {"facts_techniques", "facts_zubaydah"}
	for quantile in (0.90, 0.95, 0.99, 1.0):
		kept, dropped = get_shares(paragraphs, vectors, control, "bybee1", "levin", (statute, override), quantile)
		assert kept - dropped > 0.5, (quantile, kept, dropped)
		disavowed, untouched = get_shares(paragraphs, vectors, control, "bybee1", "status2009", (override, statute), quantile)
		assert disavowed > untouched, (quantile, disavowed, untouched)
		redone, restated = get_shares(paragraphs, vectors, control, "bybee2", "techniques2005", (analysis, facts), quantile)
		assert redone > restated and redone > 0.8, (quantile, redone, restated)


if __name__ == "__main__":
	check_inputs()
	check_alignment()
	check_ordering()
	print("all checks passed")
