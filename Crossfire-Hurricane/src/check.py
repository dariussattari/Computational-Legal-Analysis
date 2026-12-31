"""The one runnable check: model claims, the cite parsers, and data integrity.

Run: python3 src/check.py
"""

import numpy as np

import model
import settings
from records import CATCHABLE, FACT_LOCI, FACT_SOURCES, KINDS, load_applications, load_errors, load_reviewers, parse_es_pages, parse_pages


def check_model() -> None:
	for p in np.linspace(0.01, 0.99, 99):
		for beta_low, beta_high in [(0.0, 0.5), (0.1, 0.6), (0.4, 0.99)]:
			assert model.get_miss_probability(3, p, beta_low) < model.get_miss_probability(3, p, beta_high) < model.get_miss_probability(1, p, beta_high)
	assert abs(model.get_miss_probability(1000, 0.5, 0.6) - model.get_miss_floor(0.5, 0.6)) < 1e-12
	assert model.get_effective_reviews(4, 0.0) == 4 and model.get_effective_reviews(4, 1.0) == 1
	lo, hi = model.get_wilson_interval(14, 17)
	assert 0.5 < lo < 14 / 17 < hi < 1.0
	assert model.get_wilson_interval(0, 0) == (0.0, 1.0)


def check_parsers() -> None:
	assert parse_es_pages("viii-ix; x") == {8, 9, 10}
	assert parse_es_pages("xi; xii-xiii") == {11, 12, 13}
	assert parse_pages("129 & n.12; 131-132") == {129, 131, 132}


def check_data() -> None:
	applications = load_applications(settings.DATA_DIR)
	assert len(applications) == settings.APPLICATIONS
	assert [a.seq for a in applications] == list(range(1, settings.APPLICATIONS + 1))
	assert all(a.date < b.date for a, b in zip(applications, applications[1:]))

	reviewers = load_reviewers(settings.DATA_DIR)
	assert {r.facts for r in reviewers} <= FACT_SOURCES
	assert [r.order for r in reviewers] == list(range(1, len(reviewers) + 1))

	errors = load_errors(settings.DATA_DIR)
	assert len(errors) == 17, len(errors)
	assert [e.item for e in errors] == list(range(1, 18))
	assert len({e.id for e in errors}) == len(errors)
	assert {e.kind for e in errors} <= KINDS
	assert {e.fact_locus for e in errors} <= FACT_LOCI
	assert {e.catchable_by for e in errors} <= CATCHABLE
	assert all(1 <= e.first_app <= e.last_app <= settings.APPLICATIONS for e in errors)
	assert sum(e.first_app == 1 for e in errors) == 7, "the Executive Summary lists seven first-application errors"
	es_pages = set().union(*(parse_es_pages(e.es_page) for e in errors))
	assert es_pages <= set(settings.ES_PAGES), sorted(es_pages)
	body_pages = set().union(*(parse_pages(e.body_page) for e in errors if e.body_page))
	assert body_pages <= set(range(settings.CHAPTER_FIVE.start, settings.CHAPTER_EIGHT.stop)), sorted(body_pages)


if __name__ == "__main__":
	check_model()
	check_parsers()
	check_data()
	print("all checks passed")
