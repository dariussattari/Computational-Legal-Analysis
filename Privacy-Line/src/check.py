"""The one runnable check: inputs, segmentation, reference coding, and the contrast's symmetries.

Run: python3 src/check.py   (after segment.py and embed.py)
"""

import numpy as np

import settings
from records import ROLES, load_cases, load_facts, load_paragraphs, load_smith_sections, load_texts
from within import build_reference, case_delta, contrast, opinion_groups


def check_inputs() -> None:
	for item in load_cases(settings.DATA_DIR) + load_texts(settings.DATA_DIR):
		assert (settings.NATSEC_DIR / item.path).exists(), item.path
	sections = load_smith_sections(settings.DATA_DIR)
	assert set(settings.SIDE_A) | set(settings.SIDE_B) <= {s.section for s in sections}
	assert not set(settings.SIDE_A) & set(settings.SIDE_B)
	for opinion in {s.opinion for s in sections}:
		spans = sorted((s.first, s.last) for s in sections if s.opinion == opinion)
		assert all(a[1] < b[0] for a, b in zip(spans, spans[1:])), "overlapping Smith sections"


def check_paragraphs() -> None:
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	vectors = np.load(settings.PROC_DIR / "embeddings.npy")
	assert len(paragraphs) == len(vectors)
	assert {p.role for p in paragraphs} <= ROLES
	for case in load_cases(settings.DATA_DIR):
		groups = opinion_groups(paragraphs, vectors, case.id)
		roles = [role for role, _, _ in groups.values()]
		assert roles.count("majority") == 1, (case.id, roles)
		assert all(author for _, author, _ in groups.values()), (case.id, "missing author")
	smith = [p for p in paragraphs if p.source == settings.REFERENCE_CASE]
	sections = load_smith_sections(settings.DATA_DIR)
	for section in sections:
		assert any(p.opinion == section.opinion and p.index == section.last for p in smith), section.section
	# Every Smith opinion's sections cover all its paragraphs, so no reasoning drops out of the reference.
	for opinion in {s.opinion for s in sections}:
		covered = {i for s in sections if s.opinion == opinion for i in range(s.first, s.last + 1)}
		assert covered == {p.index for p in smith if p.opinion == opinion}, f"Smith opinion {opinion} sections do not match its paragraphs"
	# No window starts mid-sentence in an opinion (the old fixed-width wrap left citation tails).
	assert not [p for p in paragraphs if p.role != "text" and p.text[0].islower() and p.source == settings.REFERENCE_CASE]
	# Every facts row names a Part that exists, and dropping facts never removes a whole opinion.
	facts = load_facts(settings.DATA_DIR)
	assert all(any((p.source, p.author, p.part) == f for p in paragraphs) for f in facts), "facts.csv names a missing Part"
	for case in load_cases(settings.DATA_DIR):
		assert len(opinion_groups(paragraphs, vectors, case.id, facts)) == len(opinion_groups(paragraphs, vectors, case.id)), case.id
	reference = build_reference(paragraphs, vectors, sections)
	assert reference.side_a.sum() > 0 and reference.side_b.sum() > 0
	# Contrast is antisymmetric in the two sides, and delta vanishes when both sides are the same group.
	some = vectors[[i for i, p in enumerate(paragraphs) if p.source == "carpenter"]]
	assert abs(contrast(some, reference, reference.side_a, reference.side_b) + contrast(some, reference, reference.side_b, reference.side_a)) < 1e-9
	assert abs(case_delta(opinion_groups(paragraphs, vectors, "carpenter"), reference, reference.side_a, reference.side_a)) < 1e-9


if __name__ == "__main__":
	check_inputs()
	check_paragraphs()
	print("all checks passed")
